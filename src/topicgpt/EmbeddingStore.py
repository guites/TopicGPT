import os
import tempfile

import numpy as np


class EmbeddingStore:
    """
    Array-compatible wrapper around either in-memory embeddings or a disk-backed
    memmap used during Chroma-backed runs.
    """

    def __init__(
        self,
        matrix,
        source_type: str = "memory",
        path: str | None = None,
        document_ids: list[str] | None = None,
        owns_path: bool = False,
    ) -> None:
        self.matrix = matrix
        self.source_type = source_type
        self.path = path
        self.document_ids = document_ids
        self.owns_path = owns_path
        self.materialization_status = "ready"

    @classmethod
    def from_array(
        cls,
        embeddings,
        source_type: str = "memory",
        document_ids: list[str] | None = None,
    ) -> "EmbeddingStore":
        return cls(
            matrix=np.asarray(embeddings),
            source_type=source_type,
            document_ids=document_ids,
        )

    @classmethod
    def create_memmap(
        cls,
        shape: tuple[int, int],
        dtype=np.float32,
        working_directory: str | None = None,
        source_type: str = "chromadb",
        document_ids: list[str] | None = None,
    ) -> "EmbeddingStore":
        workdir = working_directory or tempfile.gettempdir()
        os.makedirs(workdir, exist_ok=True)
        handle = tempfile.NamedTemporaryFile(
            prefix="topicgpt-embeddings-",
            suffix=".dat",
            dir=workdir,
            delete=False,
        )
        handle.close()
        matrix = np.memmap(handle.name, dtype=dtype, mode="w+", shape=shape)
        return cls(
            matrix=matrix,
            source_type=source_type,
            path=handle.name,
            document_ids=document_ids,
            owns_path=True,
        )

    @property
    def shape(self) -> tuple[int, ...]:
        return self.matrix.shape

    @property
    def dtype(self):
        return self.matrix.dtype

    def __getitem__(self, item):
        return self.matrix[item]

    def write_rows(self, row_indices, values) -> None:
        self.matrix[row_indices] = values

    def flush(self) -> None:
        if hasattr(self.matrix, "flush"):
            self.matrix.flush()

    def to_numpy(self, copy: bool = True) -> np.ndarray:
        array = np.asarray(self.matrix)
        return np.array(array, copy=True) if copy else array

    def release(self, remove_file: bool = True) -> None:
        self.flush()
        self.materialization_status = "released"
        if remove_file and self.path and self.owns_path and os.path.exists(self.path):
            os.remove(self.path)

