from collections import Counter
from dataclasses import dataclass, field

import numpy as np

from topicgpt.EmbeddingStore import EmbeddingStore


class ChromaEmbeddingValidationError(ValueError):
    pass


@dataclass
class EmbeddingCoverageReport:
    requested_document_count: int
    matched_document_count: int = 0
    missing_ids: list[str] = field(default_factory=list)
    duplicate_ids: list[str] = field(default_factory=list)
    invalid_dimension_ids: list[str] = field(default_factory=list)
    invalid_value_ids: list[str] = field(default_factory=list)
    source_dimension: int | None = None
    status: str = "pending"

    def finalize(self) -> "EmbeddingCoverageReport":
        if (
            self.missing_ids
            or self.duplicate_ids
            or self.invalid_dimension_ids
            or self.invalid_value_ids
        ):
            self.status = "invalid"
        else:
            self.status = "valid"
        return self


class ChromaEmbeddingSource:
    def __init__(
        self,
        persist_directory: str,
        collection_name: str,
        batch_size: int = 1000,
        include_documents: bool = False,
        working_directory: str | None = None,
    ) -> None:
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.batch_size = batch_size
        self.include_documents = include_documents
        self.working_directory = working_directory

    def _create_client(self):
        try:
            import chromadb
        except ImportError as exc:
            raise ImportError(
                "chromadb is required for embedding_source='chromadb'."
            ) from exc
        return chromadb.PersistentClient(path=self.persist_directory)

    def _get_collection(self):
        if not self.persist_directory:
            raise ChromaEmbeddingValidationError(
                "chromadb_config.persist_directory is required."
            )
        if not self.collection_name:
            raise ChromaEmbeddingValidationError(
                "chromadb_config.collection_name is required."
            )
        client = self._create_client()
        try:
            return client.get_collection(name=self.collection_name)
        except Exception as exc:
            raise ChromaEmbeddingValidationError(
                f"Unable to open Chroma collection '{self.collection_name}'."
            ) from exc

    def materialize_embeddings(
        self,
        document_ids: list[str],
    ) -> tuple[EmbeddingCoverageReport, EmbeddingStore | None]:
        if not document_ids:
            raise ChromaEmbeddingValidationError(
                "document_ids are required for embedding_source='chromadb'."
            )
        if len(document_ids) != len(set(document_ids)):
            duplicate_ids = [
                doc_id for doc_id, count in Counter(document_ids).items() if count > 1
            ]
            report = EmbeddingCoverageReport(
                requested_document_count=len(document_ids),
                duplicate_ids=duplicate_ids,
                status="invalid",
            )
            return report, None
        if self.batch_size <= 0:
            raise ChromaEmbeddingValidationError(
                "chromadb_config.batch_size must be a positive integer."
            )

        collection = self._get_collection()
        report = EmbeddingCoverageReport(requested_document_count=len(document_ids))
        store = None

        try:
            for start in range(0, len(document_ids), self.batch_size):
                batch_ids = document_ids[start : start + self.batch_size]
                result = collection.get(ids=batch_ids, include=["embeddings"])
                returned_ids = list(result.get("ids") or [])
                returned_embeddings = list(result.get("embeddings") or [])

                counts = Counter(returned_ids)
                duplicates = [
                    doc_id for doc_id, count in counts.items() if count > 1
                ]
                if duplicates:
                    report.duplicate_ids.extend(duplicates)

                returned_map = {}
                for doc_id, embedding in zip(returned_ids, returned_embeddings):
                    returned_map.setdefault(doc_id, []).append(embedding)

                missing = [doc_id for doc_id in batch_ids if doc_id not in returned_map]
                if missing:
                    report.missing_ids.extend(missing)
                    continue

                ordered_rows = []
                for doc_id in batch_ids:
                    embeddings_for_id = returned_map.get(doc_id, [])
                    if len(embeddings_for_id) != 1:
                        report.duplicate_ids.append(doc_id)
                        continue

                    embedding = np.asarray(embeddings_for_id[0], dtype=np.float32)
                    if embedding.ndim != 1:
                        report.invalid_dimension_ids.append(doc_id)
                        continue

                    if report.source_dimension is None:
                        report.source_dimension = int(embedding.shape[0])
                        store = EmbeddingStore.create_memmap(
                            shape=(len(document_ids), report.source_dimension),
                            dtype=np.float32,
                            working_directory=self.working_directory,
                            source_type="chromadb",
                            document_ids=document_ids,
                        )
                    elif embedding.shape[0] != report.source_dimension:
                        report.invalid_dimension_ids.append(doc_id)
                        continue

                    if not np.isfinite(embedding).all():
                        report.invalid_value_ids.append(doc_id)
                        continue

                    ordered_rows.append((doc_id, embedding))

                if store is None:
                    continue

                row_indices = []
                row_values = []
                for doc_id, embedding in ordered_rows:
                    row_indices.append(start + batch_ids.index(doc_id))
                    row_values.append(embedding)

                if row_values:
                    store.write_rows(row_indices, np.asarray(row_values, dtype=np.float32))
                    report.matched_document_count += len(row_values)

            report.finalize()
            if report.status != "valid":
                if store is not None:
                    store.release(remove_file=True)
                return report, None

            store.flush()
            return report, store
        except Exception:
            if store is not None:
                store.release(remove_file=True)
            raise
