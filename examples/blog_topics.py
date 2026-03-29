"""
Generate topics from a sample of blog posts stored in a SQLite database.

Usage:
    python blog_topics.py --db path/to/your.db --api-key sk-... [options]
"""

import argparse
import sqlite3
import random

from topicgpt.TopicGPT import TopicGPT


def load_feed_items(db_path: str, limit: int, min_content_length: int) -> list[str]:
    """
    Load a sample of feed items from the database.

    Combines title and content into a single document string.
    Filters out items with missing or very short content.
    """
    random.seed(42)
    random_prep = """
        SELECT id FROM feed_items WHERE content IS NOT NULL AND LENGTH(content) >= :min_len
    """


    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(random_prep, {"min_len": min_content_length}).fetchall()
    if not rows:
        raise ValueError(f"No feed item ids found in {db_path} matching the filter criteria.")
    ids = [row[0] for row in rows]

    random_ids = random.sample(ids, limit)
    placeholders = ', '.join(['?'] * len(random_ids))

    query = f"""
        SELECT title, content
        FROM feed_items
        WHERE id IN ({placeholders})
        """
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(query, random_ids).fetchall()

    if not rows:
        raise ValueError(f"No feed items found in {db_path} matching the filter criteria.")

    # Combine title + content so the model sees both signals
    corpus = []
    corpus_characters = 0
    for title, content in rows:
        title_content = f"{title}\n\n{content}"
        corpus_characters += len(title_content)
        corpus.append(title_content)
    print(f"Loaded {len(corpus)} documents from {db_path}; Total {corpus_characters} characters.")
    return corpus


def main():
    parser = argparse.ArgumentParser(description="Run TopicGPT on a sample of blog posts.")
    parser.add_argument("--db", required=True, help="Path to the SQLite database file.")
    parser.add_argument("--api-key", required=True, help="OpenAI API key.")
    parser.add_argument("--embedding-model", required=False, default="text-embedding-3-small", help="OpenAI embedding model")
    parser.add_argument(
        "--limit",
        type=int,
        default=2000,
        help="Number of feed items to sample (default: 2000). Minimum recommended: 1000.",
    )
    parser.add_argument(
        "--n-topics",
        type=int,
        default=None,
        help="Number of topics to find. Omit to let HDBSCAN decide automatically.",
    )
    parser.add_argument(
        "--min-content-length",
        type=int,
        default=100,
        help="Minimum character length of content to include (default: 100).",
    )
    parser.add_argument(
        "--save-embeddings",
        action="store_true",
        default=True,
        help="Save computed embeddings to disk for reuse.",
    )
    parser.add_argument(
        "--path-saved-embeddings",
        type=str,
        required=False,
        help="Path to file with previously computed embeddings.",
    )
    args = parser.parse_args()

    corpus = load_feed_items(args.db, args.limit, args.min_content_length)

    use_saved_embeddings = args.path_saved_embeddings is not None

    tm = TopicGPT(
        api_key=args.api_key,
        n_topics=args.n_topics,
        use_saved_embeddings=use_saved_embeddings,
        path_saved_embeddings=args.path_saved_embeddings,
        embedding_model=args.embedding_model
    )

    print(str(tm))

    try:
        tm.fit(corpus)
    except Exception as e:
        print(f"Unhandled error during TopicGPT.fit: {e}")
        raise e
    finally:
        # Always attempt to save embeddings to prevent
        # having to reembbed on unrelated failures
        if args.save_embeddings:
            tm.save_embeddings()
            print("Embeddings saved to SavedEmbeddings/embeddings.pkl")

    print("\n--- Discovered Topics ---")
    tm.print_topics()


if __name__ == "__main__":
    main()
