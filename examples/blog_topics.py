"""
Generate topics from a sample of blog posts stored in a SQLite database.
"""

import argparse
import sqlite3
import random
import os
import sys
import uuid
from datetime import date, datetime

from topicgpt.TopicGPT import TopicGPT

def load_feed_items_more_recent_than(db_path: str, min_content_length: int, cutoff_date: date) -> tuple[list[int],list[str]]:
    """
    Load all feed items from the database that have a published_at >= cutoff_date

    Combines title and content into a single document string.
    Filters out items with missing or very short content.

    Returns:
        tuple: list of document ids from database, list of combined documents
    """
    query = """
        SELECT id, title, content
        FROM feed_items
        WHERE published_at >= :cutoff_date AND
        content IS NOT NULL
        AND LENGTH(content) >= :min_len
        """
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(query, {"min_len": min_content_length, "cutoff_date": cutoff_date.isoformat()}).fetchall()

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
        "--cutoff-date",
        type=str,
        required=True,
        help="Cutoff date for the oldest post publication date. Format YYYY-MM-DD.",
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

    try:
        cutoff_date = datetime.strptime(args.cutoff_date, "%Y-%m-%d").date()
    except ValueError as e:
        print(f"Incorrect value for cutoff_date: {str(e)}")
        sys.exit(1)

    document_ids, corpus = load_feed_items_more_recent_than(args.db, args.min_content_length, cutoff_date)

    use_saved_embeddings = args.path_saved_embeddings is not None

    if not use_saved_embeddings:
        print("Embeddings are going to be saved after generation.")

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
