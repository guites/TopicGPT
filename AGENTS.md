# TopicGPT Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-04-16

## Active Technologies
- ChromaDB local persistent collections for document embeddings; on-disk NumPy memmap working files for batch materialization; existing pickle storage retained for backward compatibility; vocabulary embeddings retained as the existing in-memory dictionary workflow (001-vector-db-embeddings)

- Python 3.11 + `openai>=1.0.0`, `numpy`, `hdbscan`, `umap-learn`, `scikit-learn`, `plotly`, `tqdm`, `chromadb` (001-vector-db-embeddings)

## Project Structure

```text
src/
tests/
```

## Commands

cd src && pytest && ruff check .

## Code Style

Python 3.11: Follow standard conventions

## Recent Changes
- 001-vector-db-embeddings: Added Python 3.11 + `openai>=1.0.0`, `numpy`, `hdbscan`, `umap-learn`, `scikit-learn`, `plotly`, `tqdm`, `chromadb`

- 001-vector-db-embeddings: Added Python 3.11 + `openai>=1.0.0`, `numpy`, `hdbscan`, `umap-learn`, `scikit-learn`, `plotly`, `tqdm`, `chromadb`

<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
