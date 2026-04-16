# Contract: TopicGPT ChromaDB Embedding API

## Purpose

Define the public library surface needed to support ChromaDB-backed document
embeddings without breaking existing direct-array and pickle-based workflows.

## Constructor Contract

`TopicGPT(...)` remains the main entry point.

### New Inputs

- `embedding_source`: optional selector with values `compute`, `pickle`,
  `chromadb`, or `direct`
- `document_ids`: optional ordered list of stable string IDs aligned with the
  provided corpus; required when `embedding_source="chromadb"`
- `chromadb_config`: optional mapping required when
  `embedding_source="chromadb"`

### `chromadb_config` required keys

- `persist_directory`
- `collection_name`

### `chromadb_config` optional keys

- `batch_size`
- `include_documents`
- `working_directory`

## Behavioral Contract

### `fit(corpus, verbose=True)`

- MUST accept the existing corpus input shape
- MUST validate the ChromaDB configuration before clustering when
  `embedding_source="chromadb"`
- MUST fail before final topic output when any requested document ID is missing,
  duplicated, invalid, or dimensionally inconsistent in the Chroma collection
- MUST analyze the full validated corpus even when embeddings are materialized
  from ChromaDB in batches
- MUST preserve the existing topic extraction and topic description outputs for
  successful runs

### `visualize_clusters()`

- MUST continue to work after a Chroma-backed fit
- MUST source document embeddings from shared backing storage rather than
  requiring every topic object to carry a full in-memory embedding slice

### Topic prompting and mutation operations

- `knn_search`
- `split_topic_*`
- `combine_topics`
- `add_new_topic_keyword`
- `delete_topic`

Each MUST continue to operate after a Chroma-backed fit by reading document
embeddings through the shared topic/embedding view rather than assuming eager
per-topic arrays.

### `save_embeddings(path=...)`

- MUST keep the legacy pickle export behavior available for users who want a
  file-based snapshot after a Chroma-backed or computed run
- MUST document whether the export source was direct, pickle, computed, or
  Chroma-backed

## Validation Errors

The public workflow MUST surface user-actionable errors for:

- missing `document_ids`
- Chroma configuration missing `persist_directory` or `collection_name`
- corpus/document-ID length mismatch
- missing Chroma records
- duplicate Chroma records for requested IDs
- inconsistent embedding dimensionality
- unavailable Chroma persistence path or collection

## Backward Compatibility

- Existing users who provide `document_embeddings` directly MUST not be forced
  to configure ChromaDB
- Existing users who rely on `use_saved_embeddings=True` and pickle files MUST
  retain their current workflow
- OpenAI/Azure prompting configuration remains unchanged by the ChromaDB option
