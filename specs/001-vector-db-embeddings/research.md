# Research: ChromaDB Embedding Support

## Decision: Use local ChromaDB persistent collections as the initial vector-store integration

**Rationale**: Chroma supports a local persistent client for on-disk storage and
uses collections as the fundamental storage and query unit. Collections store
unique record IDs with embeddings and optional metadata, which matches TopicGPT's
need for stable corpus-to-embedding mapping and local reuse without a pickle
export. citeturn0search3turn0search5turn0search2

**Alternatives considered**:
- Generic “any vector database” interface now: rejected because the current
  feature request explicitly narrows the local vector-store assumption to
  ChromaDB and broader abstraction would add planning and testing scope without
  immediate user value.
- Chroma Cloud or server-only deployments: rejected for this feature because
  the request is specifically about local reuse and local storage.

## Decision: Require explicit stable document IDs for corpus-to-Chroma mapping

**Rationale**: Chroma collections use unique string IDs for records, and `get`
operations return records by ID or pagination. Requiring the caller to supply a
stable document-ID list alongside the corpus gives TopicGPT a deterministic way
to validate coverage and reconstruct result order before clustering. citeturn0search2turn0search7

**Alternatives considered**:
- Derive IDs from raw document text automatically: rejected because text
  normalization ambiguity can cause silent mismatches and weak reproducibility.
- Match by stored document payload only: rejected because Chroma allows storing
  embeddings and metadata without documents, so document text is not a reliable
  required key. citeturn0search0

## Decision: Materialize Chroma embeddings into a disk-backed NumPy memmap before clustering

**Rationale**: TopicGPT’s current clustering path expects a full array-like
document-embedding matrix, and UMAP/HDBSCAN are already wired around NumPy-style
inputs. A disk-backed memmap keeps the existing algorithm boundary mostly
unchanged while removing the requirement that the full high-dimensional matrix be
resident in RAM at once.

**Alternatives considered**:
- Stream directly from Chroma into the existing clustering functions: rejected
  because the current clustering and topic-extraction code expects indexed,
  repeated access over a complete embedding matrix.
- Replace UMAP/HDBSCAN with fully streaming algorithms: rejected because that
  would materially change TopicGPT’s topic behavior and substantially expand the
  feature beyond storage integration.
- Load Chroma results into a normal in-memory `np.ndarray`: rejected because it
  does not satisfy the feature’s large-corpus memory goal.

## Decision: Keep vocabulary embeddings on the existing OpenAI/in-memory path

**Rationale**: TopicGPT computes vocabulary embeddings from the filtered corpus
vocabulary and uses them for centroid-similarity top-word extraction. The
clarified scope of this feature is document-scale memory pressure, not a second
storage migration for vocabulary embeddings. Keeping vocab embeddings on the
current path preserves existing top-word behavior and avoids coupling a
different-sized data flow to the new Chroma integration.

**Alternatives considered**:
- Store vocabulary embeddings in ChromaDB too: rejected because the clarified
  feature scope limits ChromaDB support to document embeddings.
- Support both in-memory and Chroma-backed vocabulary embeddings now: rejected
  because it adds public API and validation complexity without addressing the
  core large-corpus bottleneck.

## Decision: Avoid duplicating full document embeddings inside each Topic object after clustering

**Rationale**: Even if ingestion is disk-backed, the current topic-construction
and prompting layers concatenate and store per-topic embedding arrays, which
would recreate the full embedding corpus in memory after clustering. The design
must move topic storage to document-index references plus shared embedding access
so that `visualize_clusters`, `knn_search`, split/combine, and delete flows can
operate over shared backing storage instead of duplicate arrays.

**Alternatives considered**:
- Keep topic-level arrays unchanged: rejected because it defeats the memory goal
  once topics are extracted.
- Drop prompting and mutation features for Chroma-backed analyses: rejected
  because the specification requires existing topic-analysis outputs and user
  workflows to remain available.

## Decision: Preserve pickle and computed-embedding workflows as first-class alternatives

**Rationale**: The constitution requires stable Python APIs and backward
compatibility for existing user workflows. ChromaDB is an additive embedding
source, not a replacement for direct arrays or saved pickle embeddings.

**Alternatives considered**:
- Deprecate pickle immediately: rejected because existing users already rely on
  it and the feature request only adds a new source.
- Route vocabulary embeddings through ChromaDB in the same feature: rejected
  because the clarified request is about document-embedding scale, not
  vocabulary-storage migration.
