"""
Generate topics from a sample of blog posts stored in a SQLite database.

Usage:
    python blog_topics.py --db path/to/your.db --api-key sk-... [options]
"""

import argparse
import sqlite3
import random
import os
import sys
import uuid

from topicgpt.TopicGPT import TopicGPT


def load_feed_items(db_path: str, limit: int, min_content_length: int) -> tuple[list[int],list[str]]:
    """
    Load a sample of feed items from the database.

    Combines title and content into a single document string.
    Filters out items with missing or very short content.

    Returns:
        tuple: list of document ids from database, list of combined documents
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
        SELECT id, title, content
        FROM feed_items
        WHERE id IN ({placeholders})
        """
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(query, random_ids).fetchall()

    if not rows:
        raise ValueError(f"No feed items found in {db_path} matching the filter criteria.")

    # Combine title + content so the model sees both signals
    corpus = []
    document_ids = []
    corpus_characters = 0
    for _id, title, content in rows:
        title_content = f"{title}\n\n{content}"
        corpus_characters += len(title_content)
        corpus.append(title_content)
        document_ids.append(_id)
    print(f"Loaded {len(corpus)} documents from {db_path}; Total {corpus_characters} characters.")
    return document_ids, corpus


def main():
    parser = argparse.ArgumentParser(description="Run TopicGPT on a sample of blog posts.")
    parser.add_argument("--db", required=True, help="Path to the SQLite database file.")
    parser.add_argument(
        "--limit",
        type=int,
        default=2000,
        help="Number of feed items to sample (default: 2000). Minimum recommended: 1000.",
    )
    parser.add_argument(
        "--min-content-length",
        type=int,
        default=100,
        help="Minimum character length of content to include (default: 100).",
    )
    parser.add_argument(
        "--path-saved-embeddings",
        type=str,
        required=False,
        help="Path to file with previously computed embeddings.",
    )
    args = parser.parse_args()

    document_ids, corpus = load_feed_items(args.db, args.limit, args.min_content_length)

    use_saved_embeddings = args.path_saved_embeddings is not None

    try:
        api_key = os.environ["OPENAI_API_KEY"]
        print("OpenAI key loaded successfully")
    except KeyError:
        print("Set the OpenAI key via OPENAI_API_KEY environment variable.")
        sys.exit(1)

    tm = TopicGPT(
        openai_prompting_model="gpt-5.4-nano",
        api_key=api_key,
        use_saved_embeddings=use_saved_embeddings,
        path_saved_embeddings=args.path_saved_embeddings,
        embedding_model="text-embedding-3-small"
    )

    print(str(tm))

    try:
        tm.fit(corpus=corpus, verbose=True, document_ids=document_ids)
    except Exception as e:
        print(f"Unhandled error during TopicGPT.fit: {e}")
        raise e
    finally:
        # Always attempt to save embeddings to prevent
        # having to reembbed on unrelated failures
        # Only save embeddings if they weren't provided
        if not use_saved_embeddings:
            filename = f"{str(uuid.uuid4())}.pkl"
            save_path = os.path.join("SavedEmbeddings", filename)
            tm.save_embeddings(save_path)
            print(f"Embeddings saved to {save_path}")

    print("\n--- Discovered Topics ---")
    tm.print_topics()


if __name__ == "__main__":
    main()
