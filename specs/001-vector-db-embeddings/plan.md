# Implementation Plan: ChromaDB Embedding Support

**Branch**: `001-vector-db-embeddings` | **Date**: 2026-04-16 | **Spec**: [spec.md](/home/glb/Projects/TopicGPT/specs/001-vector-db-embeddings/spec.md)
**Input**: Feature specification from `/home/glb/Projects/TopicGPT/specs/001-vector-db-embeddings/spec.md`

## Summary

Add a ChromaDB-backed document-embedding workflow to TopicGPT that lets users
analyze corpora whose full embedding matrix should not live in RAM at once. The
design keeps the existing clustering and topic-description pipeline, introduces
an explicit embedding-source abstraction with a ChromaDB adapter, materializes
document embeddings into a disk-backed matrix for array-compatible downstream
processing, and refactors topic storage/prompting to avoid duplicating the full
embedding corpus in memory after clustering.

## Technical Context

**Language/Version**: Python 3.11  
**Primary Dependencies**: `openai>=1.0.0`, `numpy`, `hdbscan`, `umap-learn`, `scikit-learn`, `plotly`, `tqdm`, `chromadb`  
**Storage**: ChromaDB local persistent collections for document embeddings; on-disk NumPy memmap working files for batch materialization; existing pickle storage retained for backward compatibility  
**Testing**: Existing `unittest` coverage in `test/`; add targeted regression tests for constructor validation, Chroma-backed fit flow, coverage failures, and prompting/topic operations over disk-backed embeddings  
**Target Platform**: Cross-platform Python package running on a single machine with local disk access  
**Project Type**: Python library  
**Performance Goals**: Process corpora whose document-embedding matrix exceeds practical RAM limits while still analyzing 100% of mapped documents in one run  
**Constraints**: Preserve existing pickle/computed workflows; keep provider configuration separate from embedding-source selection; require explicit corpus-to-record IDs; initial local vector database scope is ChromaDB only  
**Scale/Scope**: Single-machine analysis over large local corpora where embeddings fit on local disk but should not be duplicated in process memory

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] Public API impact is identified for `TopicGPT.__init__`, `TopicGPT.fit`,
      `TopicGPT.visualize_clusters`, `TopicGPT.save_embeddings`, and
      `TopicPrompting` methods that currently dereference in-memory
      `topic.document_embeddings_hd` and `topic.document_embeddings_ld`.
- [x] Provider boundaries remain explicit: ChromaDB is a document-embedding
      source only; OpenAI/Azure prompting and vocabulary-embedding behavior stay
      on the existing client boundary.
- [x] Reproducibility is defined around stable corpus document IDs, deterministic
      Chroma retrieval order normalization, and disk-backed materialization that
      preserves full-corpus coverage before clustering.
- [x] Automated tests are planned for every user-visible behavior change,
      including Chroma source selection, validation failures, fit-path
      regression, and topic/prompt operations after disk-backed extraction.
- [x] README, `docs/`, and `examples/` updates are required for ChromaDB setup,
      corpus-ID mapping, and large-corpus usage guidance.

## Project Structure

### Documentation (this feature)

```text
specs/001-vector-db-embeddings/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── topicgpt-chromadb-api.md
└── tasks.md
```

### Source Code (repository root)

```text
src/
└── topicgpt/
    ├── TopicGPT.py
    ├── TopicPrompting.py
    ├── TopicRepresentation.py
    ├── Clustering.py
    ├── Client.py
    ├── ExtractTopWords.py
    ├── GetEmbeddingsOpenAI.py
    ├── ChromaEmbeddingSource.py        # new
    ├── EmbeddingStore.py               # new
    └── TopicData.py                    # new or folded into TopicRepresentation

test/
├── TestTopicGPT_init_and_fit.py
├── TestTopicGPT_prompting.py
├── TestPackage/
└── fixtures/                          # new if needed for Chroma-backed tests

examples/
└── *.ipynb

docs/
├── source/
└── build/
```

**Structure Decision**: Add two focused support modules to isolate ChromaDB
retrieval and disk-backed embedding access from the existing `TopicGPT`,
`TopicRepresentation`, and `TopicPrompting` logic. Keep the main public entry
point in `src/topicgpt/TopicGPT.py` and treat ChromaDB as an optional
dependency-backed workflow rather than a separate application surface.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Disk-backed embedding store | Current pipeline and UMAP/HDBSCAN expect array-like inputs over the full corpus | Keeping only in-memory arrays fails the feature goal for large corpora |
| Topic-level lazy embedding access | `TopicPrompting` and visualization currently duplicate full embeddings across topic objects | Preserving per-topic embedding arrays would reintroduce full-memory residency after clustering |
