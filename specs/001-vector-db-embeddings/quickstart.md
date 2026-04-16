# Quickstart: ChromaDB Embedding Workflow

## Goal

Run TopicGPT against a corpus whose precomputed document embeddings are stored
in a local ChromaDB collection, while preserving the existing topic extraction,
description, visualization, and prompting workflows. Vocabulary embeddings stay
on the existing OpenAI/in-memory workflow in this feature.

## Prerequisites

1. Install TopicGPT and the ChromaDB dependency in the same Python environment.
2. Prepare a local Chroma persistent directory.
3. Create or populate one Chroma collection containing:
   - one unique string ID per corpus document
   - one embedding vector per ID
   - optional metadata and optional stored document text
4. Prepare the TopicGPT corpus in the same logical order as the `document_ids`
   list you will pass to the library.
5. Keep the existing vocabulary-embedding path available, since top-word
   extraction still relies on the current OpenAI/in-memory vocabulary
   embeddings.

## Example Flow

```python
from topicgpt.TopicGPT import TopicGPT

corpus = [
    "... document 1 ...",
    "... document 2 ...",
]

document_ids = [
    "doc-000001",
    "doc-000002",
]

tm = TopicGPT(
    api_key="<openai-api-key>",
    n_topics=20,
    embedding_source="chromadb",
    document_ids=document_ids,
    chromadb_config={
        "persist_directory": "./chroma/topicgpt",
        "collection_name": "twenty-newsgroups-embeddings",
        "batch_size": 1000,
        "working_directory": "./topicgpt-working",
    },
)

tm.fit(corpus)
tm.print_topics()
tm.visualize_clusters()
```

## Expected Behavior

1. TopicGPT validates that every `document_id` resolves to one usable Chroma
   embedding with a consistent dimension.
2. TopicGPT materializes the validated embeddings into a disk-backed working
   matrix in batches instead of requiring one all-in-memory load.
3. TopicGPT computes or accepts vocabulary embeddings through the existing
   workflow, then clusters and describes topics across the full validated
   corpus.
4. Topic prompting and topic mutation workflows continue to work after the fit.

## Failure Cases To Verify

- Missing `document_ids`
- Duplicate or missing Chroma records
- Embedding dimension mismatch inside the collection
- Unavailable Chroma persistence path or collection

## Documentation Follow-Up

- README example for Chroma-backed setup
- Reference docs for constructor parameters and validation behavior
- Example notebook showing Chroma-backed large-corpus analysis
