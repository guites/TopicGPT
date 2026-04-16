# Data Model: ChromaDB Embedding Support

## Entity: ChromaEmbeddingSourceConfig

**Purpose**: Describes how TopicGPT connects a corpus to a local ChromaDB
collection that stores precomputed document embeddings. This entity does not
apply to vocabulary embeddings in this feature.

**Fields**:
- `source_type`: fixed identifier for the embedding source; must resolve to
  `chromadb` for this feature
- `persist_directory`: local filesystem path for the Chroma persistent client
- `collection_name`: collection that stores the document embeddings
- `document_ids`: ordered list of stable corpus IDs aligned 1:1 with the input
  corpus after empty-document removal
- `batch_size`: optional retrieval batch size for materialization and validation
- `include_documents`: optional flag indicating whether Chroma documents are
  stored and should be cross-checked during validation

**Validation Rules**:
- `document_ids` length must match the filtered corpus length
- `document_ids` must be unique
- `persist_directory` and `collection_name` must both be provided for ChromaDB
- `batch_size`, if supplied, must be a positive integer

## Entity: EmbeddingCoverageReport

**Purpose**: Captures whether the selected Chroma collection can satisfy the
  requested analysis before clustering begins.

**Fields**:
- `requested_document_count`
- `matched_document_count`
- `missing_ids`
- `duplicate_ids`
- `invalid_dimension_ids`
- `invalid_value_ids`
- `source_dimension`
- `status`: `pending`, `valid`, or `invalid`

**Validation Rules**:
- `status` becomes `valid` only when every requested document ID resolves to one
  usable embedding with a consistent dimension
- any non-empty `missing_ids`, `duplicate_ids`, `invalid_dimension_ids`, or
  `invalid_value_ids` forces `status=invalid`

**State Transitions**:
- `pending -> valid`
- `pending -> invalid`

## Entity: DiskBackedEmbeddingMatrix

**Purpose**: Represents the array-compatible, disk-backed working set used by
TopicGPT’s clustering pipeline and later topic operations.

**Fields**:
- `path`: filesystem path of the memmap backing file
- `shape`: `(n_documents, embedding_dim)`
- `dtype`
- `source_type`: `chromadb`, `pickle`, or `memory`
- `document_ids`: ordered IDs matching matrix rows
- `materialization_status`: `pending`, `ready`, `released`

**Validation Rules**:
- row count must match filtered corpus length
- every row must correspond to one ordered `document_id`
- dtype and shape must remain stable throughout one analysis run

**State Transitions**:
- `pending -> ready` when all batches are written
- `ready -> released` when cleanup occurs after the run or object disposal

## Entity: VocabularyEmbeddingSet

**Purpose**: Represents the existing in-memory mapping from corpus vocabulary
terms to embedding vectors used for centroid-similarity top-word extraction.

**Fields**:
- `vocab_terms`: sorted unique vocabulary terms derived from the filtered corpus
- `embedding_dict`: mapping from vocabulary term to embedding vector
- `embedding_dimension`
- `source_type`: fixed to `openai_in_memory` for this feature

**Validation Rules**:
- every `vocab_term` must have exactly one embedding vector
- all vectors must share the same dimension
- `embedding_dict.keys()` must match `vocab_terms`

**State Transitions**:
- `pending -> ready` when vocabulary embeddings are computed or supplied
- `ready -> released` when the TopicGPT instance is discarded

## Entity: TopicDocumentView

**Purpose**: Replaces per-topic embedding duplication with a lightweight view of
which corpus rows belong to a topic.

**Fields**:
- `topic_idx`
- `document_row_indices`
- `document_texts`
- `centroid_hd`
- `centroid_ld`
- `document_similarity`
- `top_words`
- `top_word_scores`

**Validation Rules**:
- `document_row_indices` must reference valid rows in the shared embedding store
- `document_texts` length must equal `document_row_indices` length
- centroid fields must match the shared matrix dimension expectations

## Entity: AnalysisRun

**Purpose**: Tracks one end-to-end TopicGPT fit cycle that may use direct
embeddings, pickle embeddings, or a Chroma-backed source.

**Fields**:
- `corpus_size`
- `embedding_source`
- `coverage_report`
- `embedding_matrix`
- `vocabulary_embeddings`
- `labels`
- `umap_mapper`
- `status`: `initialized`, `validated`, `materialized`, `clustered`,
  `described`, `failed`

**State Transitions**:
- `initialized -> validated`
- `validated -> materialized`
- `materialized -> clustered`
- `clustered -> described`
- any state -> `failed`

## Relationships

- `ChromaEmbeddingSourceConfig` produces one `EmbeddingCoverageReport`
- `ChromaEmbeddingSourceConfig` materializes one `DiskBackedEmbeddingMatrix`
- `VocabularyEmbeddingSet` remains independent from `ChromaEmbeddingSourceConfig`
- `DiskBackedEmbeddingMatrix` is shared by one `AnalysisRun`
- `VocabularyEmbeddingSet` is shared by one `AnalysisRun`
- `AnalysisRun` produces many `TopicDocumentView` records
- `TopicDocumentView` entries reference rows in the shared
  `DiskBackedEmbeddingMatrix`
