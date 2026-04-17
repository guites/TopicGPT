import numpy as np


class IdentityMapper:
    def transform(self, embeddings):
        array = np.asarray(embeddings, dtype=float)
        if array.ndim == 1:
            array = array.reshape(1, -1)
        return array[:, :2]


class DeterministicClusterer:
    def __init__(self, labels):
        self.labels = np.asarray(labels)
        self.number_clusters_hdbscan = len(
            [label for label in np.unique(self.labels) if label != -1]
        )
        self.last_visualize = None

    def cluster_and_reduce(self, embeddings):
        array = np.asarray(embeddings, dtype=float)
        return array[:, :2], self.labels, IdentityMapper()

    def visualize_clusters_dynamic(self, embeddings, labels, texts, class_names=None):
        self.last_visualize = {
            "embeddings": np.asarray(embeddings),
            "labels": np.asarray(labels),
            "texts": list(texts),
            "class_names": list(class_names or []),
        }


class DummyEnhancer:
    def generate_topic_name_str(self, top_words, n_words=500):
        first_word = top_words[0] if top_words else "topic"
        return f"Topic {first_word}"

    def describe_topic_topwords_str(self, top_words, n_words=500):
        return ", ".join(top_words[: min(len(top_words), 5)])


class FakeEmbeddingResponse:
    def __init__(self, embedding):
        self.data = [{"embedding": embedding}]

    def __getitem__(self, key):
        return getattr(self, key)


class FakeOpenAIClient:
    def __init__(self, query_embedding):
        self._query_embedding = query_embedding
        self.embeddings = self

    def create(self, input, model):
        return FakeEmbeddingResponse(self._query_embedding)


class FakeChromaCollection:
    def __init__(self, records):
        self.records = records

    def get(self, ids, include=None):
        found_ids = []
        found_embeddings = []
        for doc_id in ids:
            if doc_id not in self.records:
                continue
            record = self.records[doc_id]
            if isinstance(record, list):
                for embedding in record:
                    found_ids.append(doc_id)
                    found_embeddings.append(embedding)
            else:
                found_ids.append(doc_id)
                found_embeddings.append(record)
        return {"ids": found_ids, "embeddings": found_embeddings}


class FakeChromaClient:
    def __init__(self, records):
        self.records = records

    def get_collection(self, name):
        return FakeChromaCollection(self.records)


def sample_corpus():
    return [
        "apple orchard fruit harvest",
        "banana smoothie fruit market",
        "",
        "rocket launch orbital mission",
        "satellite telemetry deep space",
    ]


def sample_document_ids():
    return ["doc-a", "doc-b", "doc-empty", "doc-c", "doc-d"]


def filtered_document_ids():
    return ["doc-a", "doc-b", "doc-c", "doc-d"]


def sample_document_embeddings():
    return np.asarray(
        [
            [1.0, 0.0, 0.2],
            [0.9, 0.1, 0.2],
            [0.0, 1.0, 0.2],
            [0.1, 0.9, 0.2],
        ],
        dtype=np.float32,
    )


def sample_vocab_embeddings():
    return {
        "apple": np.asarray([1.0, 0.0], dtype=np.float32),
        "banana": np.asarray([0.9, 0.1], dtype=np.float32),
        "orchard": np.asarray([1.0, 0.0], dtype=np.float32),
        "fruit": np.asarray([0.95, 0.05], dtype=np.float32),
        "rocket": np.asarray([0.0, 1.0], dtype=np.float32),
        "space": np.asarray([0.1, 0.9], dtype=np.float32),
        "satellite": np.asarray([0.0, 1.0], dtype=np.float32),
        "mission": np.asarray([0.0, 0.95], dtype=np.float32),
    }


def sample_clusterer():
    return DeterministicClusterer(labels=[0, 0, 1, 1])


def sample_chroma_records():
    embeddings = sample_document_embeddings()
    ids = filtered_document_ids()
    return {doc_id: embeddings[idx] for idx, doc_id in enumerate(ids)}
