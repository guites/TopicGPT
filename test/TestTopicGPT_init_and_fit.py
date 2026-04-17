"""
This class is used to test the init and fit functions of the TopicGPT class
"""

import os 
import sys
import inspect
currentdir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentdir = os.path.dirname(currentdir)

sys.path.insert(0, f"{parentdir}/src")
from topicgpt.TopicGPT import TopicGPT

sys.path.insert(0, parentdir) 

import openai
import pickle

import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.topicgpt.TopicRepresentation import Topic
from src.topicgpt.ChromaEmbeddingSource import ChromaEmbeddingValidationError

from src.topicgpt.Clustering import Clustering_and_DimRed
from src.topicgpt.TopwordEnhancement import TopwordEnhancement
from src.topicgpt.TopicPrompting import TopicPrompting
from test.fixtures.chromadb_embeddings import (
    DummyEnhancer,
    FakeChromaClient,
    filtered_document_ids,
    sample_chroma_records,
    sample_clusterer,
    sample_corpus,
    sample_document_ids,
    sample_vocab_embeddings,
)

DATA_AVAILABLE = os.path.exists("Data/Emebeddings/embeddings_20ng_raw.pkl")

@unittest.skipUnless(DATA_AVAILABLE, "requires external Data fixtures")
class TestTopicGPT_init_and_fit(unittest.TestCase):
    """
    Test the init and fit functions of the TopicGPT class
    """

    @classmethod
    def setUpClass(cls, sample_size = 0.1):
        """
        load the necessary data and only keep a sample of it 
        """
        print("Setting up class...")
        cls.api_key_openai = os.environ.get('api_key')
        # TODO: The 'openai.organization' option isn't read in the client API. You will need to pass it when you instantiate the client, e.g. 'OpenAI(organization=os.environ.get('OPENAI_ORG'))'
        # openai.organization = os.environ.get('OPENAI_ORG')

        with open("Data/Emebeddings/embeddings_20ng_raw.pkl", "rb")  as f:
            data_raw = pickle.load(f)

        corpus = data_raw["corpus"]
        doc_embeddings = data_raw["embeddings"]

        n_docs = int(len(corpus) * sample_size)
        cls.corpus = corpus[:n_docs]
        cls.doc_embeddings = doc_embeddings[:n_docs]

        print("Using {} out of {} documents".format(n_docs, len(data_raw["corpus"])))

        with open("Data/Emebeddings/embeddings_20ng_vocab.pkl", "rb") as f:
            cls.embeddings_vocab = pickle.load(f)

    def test_init(self):
        """
        test the init function of the TopicGPT class
        """
        print("Testing init...")
        topicgpt = TopicGPT(api_key = self.api_key_openai)
        self.assertTrue(isinstance(topicgpt, TopicGPT))

        topicgpt = TopicGPT(api_key = self.api_key_openai, 
                            n_topics= 20)
        self.assertTrue(isinstance(topicgpt, TopicGPT))

        topicgpt = TopicGPT(api_key = self.api_key_openai, 
                            n_topics= 20,
                            corpus_instruction="This is a corpus instruction", 
                            document_embeddings = self.doc_embeddings,
                            vocab_embeddings= self.embeddings_vocab)
        self.assertTrue(isinstance(topicgpt, TopicGPT))

        # check if assertions are triggered

        with self.assertRaises(AssertionError):
            topicgpt = TopicGPT(api_key = None, 
                                n_topics= 32,
                                openai_prompting_model="gpt-4",
                                max_number_of_tokens=8000,
                                corpus_instruction="This is a corpus instruction")

        with self.assertRaises(AssertionError):
            topicgpt = TopicGPT(api_key = self.api_key_openai, 
                                n_topics= 0,
                                max_number_of_tokens=8000,
                                corpus_instruction="This is a corpus instruction")

        with self.assertRaises(AssertionError):
            topicgpt = TopicGPT(api_key = self.api_key_openai, 
                                n_topics= 20,
                                max_number_of_tokens=0,
                                corpus_instruction="This is a corpus instruction")

    def test_fit(self):
        """
        test the fit function of the TopicGPT class
        """
        print("Testing fit...")

        def instance_test(topicgpt):
            topicgpt.fit(self.corpus)

            self.assertTrue(hasattr(topicgpt, "vocab"))
            self.assertTrue(hasattr(topicgpt, "topic_lis"))

            self.assertTrue(isinstance(topicgpt.vocab, list))
            self.assertTrue(isinstance(topicgpt.vocab[0], str))

            self.assertTrue(isinstance(topicgpt.topic_lis, list))
            try:
                self.assertTrue(type(topicgpt.topic_lis[0]) == Topic)
            except AssertionError as e:
                print(e)
                print(type(topicgpt.topic_lis[0]))
                print(topicgpt.topic_lis[0])

            if topicgpt.n_topics is not None:
                self.assertTrue(len(topicgpt.topic_lis) == topicgpt.n_topics)

            self.assertTrue(topicgpt.topic_lis == topicgpt.topic_prompting.topic_lis)
            self.assertTrue(topicgpt.vocab == topicgpt.topic_prompting.vocab)
            self.assertTrue(topicgpt.vocab_embeddings == topicgpt.topic_prompting.vocab_embeddings)


        topicgpt1 = TopicGPT(api_key = self.api_key_openai, 
                            n_topics= 20,
                            document_embeddings = self.doc_embeddings,
                            vocab_embeddings = self.embeddings_vocab)

        topicgpt2 = TopicGPT(api_key = self.api_key_openai,
                             n_topics= None,
                                document_embeddings = self.doc_embeddings, 
                                vocab_embeddings = self.embeddings_vocab)

        topicgpt3 = TopicGPT(api_key=self.api_key_openai, 
                              n_topics = 1,
                                document_embeddings = self.doc_embeddings,
                                vocab_embeddings = self.embeddings_vocab,
                                n_topwords=10,
                                n_topwords_description=10,
                                topword_extraction_methods=["cosine_similarity"])

        clusterer4 = Clustering_and_DimRed(
            n_dims_umap = 10,
            n_neighbors_umap = 20,
            min_cluster_size_hdbscan = 10,
            number_clusters_hdbscan= 10 # use only 10 clusters
        )

        topword_enhancement4 = TopwordEnhancement(api_key = self.api_key_openai)
        topic_prompting4 = TopicPrompting(
            api_key = self.api_key_openai,
            enhancer = topword_enhancement4,
            topic_lis = None
        )

        topicgpt4 = TopicGPT(api_key=self.api_key_openai,
                                n_topics= None,
                                    document_embeddings = self.doc_embeddings, 
                                    vocab_embeddings = self.embeddings_vocab,
                                    topic_prompting = topic_prompting4,
                                    clusterer = clusterer4,
                                    topword_extraction_methods=["tfidf"])


        topic_gpt_list = [topicgpt1, topicgpt2, topicgpt3, topicgpt4]

        for topic_gpt in topic_gpt_list:
            instance_test(topic_gpt)




if __name__ == "__main__":
    unittest.main()


class TestTopicGPTChromaInitAndFit(unittest.TestCase):
    def build_topicgpt(self, **kwargs):
        chromadb_config = {
            "persist_directory": "/tmp/fake-chroma",
            "collection_name": "topicgpt-test",
        }
        working_directory = kwargs.pop("working_directory", None)
        if working_directory is not None:
            chromadb_config["working_directory"] = working_directory

        return TopicGPT(
            api_key="test-key",
            n_topics=2,
            embedding_source="chromadb",
            document_ids=kwargs.pop("document_ids", sample_document_ids()),
            chromadb_config=chromadb_config,
            vocab_embeddings=kwargs.pop("vocab_embeddings", sample_vocab_embeddings()),
            clusterer=kwargs.pop("clusterer", sample_clusterer()),
            enhancer=kwargs.pop("enhancer", DummyEnhancer()),
            use_saved_embeddings=False,
            **kwargs,
        )

    def test_chromadb_fit_materializes_embeddings_and_topics(self):
        with TemporaryDirectory() as tmpdir:
            topicgpt = self.build_topicgpt(working_directory=tmpdir)
            with patch(
                "topicgpt.ChromaEmbeddingSource.ChromaEmbeddingSource._create_client",
                return_value=FakeChromaClient(sample_chroma_records()),
            ):
                topicgpt.fit(sample_corpus(), verbose=False)

            self.assertEqual(topicgpt.embedding_source, "chromadb")
            self.assertEqual(topicgpt.coverage_report.status, "valid")
            self.assertEqual(topicgpt.filtered_document_ids, filtered_document_ids())
            self.assertEqual(len(topicgpt.topic_lis), 2)
            self.assertEqual(topicgpt.document_embedding_store.source_type, "chromadb")
            all_ids = []
            for topic in topicgpt.topic_lis:
                self.assertEqual(topic.document_embeddings_hd.shape[1], 3)
                all_ids.extend(topic.document_ids)
            self.assertEqual(sorted(all_ids), sorted(filtered_document_ids()))
            topicgpt.close()

    def test_chromadb_fit_reuses_existing_vocab_embeddings(self):
        provided_vocab_embeddings = sample_vocab_embeddings()
        topicgpt = self.build_topicgpt(vocab_embeddings=provided_vocab_embeddings)
        with patch(
            "topicgpt.ChromaEmbeddingSource.ChromaEmbeddingSource._create_client",
            return_value=FakeChromaClient(sample_chroma_records()),
        ):
            topicgpt.fit(sample_corpus(), verbose=False)
            first_topic_count = len(topicgpt.topic_lis)
            topicgpt.fit(sample_corpus(), verbose=False)

        self.assertIs(topicgpt.vocab_embeddings, provided_vocab_embeddings)
        self.assertEqual(len(topicgpt.topic_lis), first_topic_count)
        topicgpt.close()

    def test_chromadb_fit_fails_for_missing_records(self):
        topicgpt = self.build_topicgpt()
        missing_record_map = sample_chroma_records()
        missing_record_map.pop("doc-d")
        with patch(
            "topicgpt.ChromaEmbeddingSource.ChromaEmbeddingSource._create_client",
            return_value=FakeChromaClient(missing_record_map),
        ):
            with self.assertRaises(ChromaEmbeddingValidationError):
                topicgpt.fit(sample_corpus(), verbose=False)

    def test_chromadb_fit_fails_for_duplicate_document_ids(self):
        topicgpt = self.build_topicgpt(
            document_ids=["doc-a", "doc-a", "doc-empty", "doc-c", "doc-d"],
        )
        with patch(
            "topicgpt.ChromaEmbeddingSource.ChromaEmbeddingSource._create_client",
            return_value=FakeChromaClient(sample_chroma_records()),
        ):
            with self.assertRaises(ChromaEmbeddingValidationError):
                topicgpt.fit(sample_corpus(), verbose=False)

    def test_chromadb_fit_fails_for_invalid_dimensions(self):
        topicgpt = self.build_topicgpt()
        invalid_dimension_map = sample_chroma_records()
        invalid_dimension_map["doc-d"] = invalid_dimension_map["doc-d"][:2]
        with patch(
            "topicgpt.ChromaEmbeddingSource.ChromaEmbeddingSource._create_client",
            return_value=FakeChromaClient(invalid_dimension_map),
        ):
            with self.assertRaises(ChromaEmbeddingValidationError):
                topicgpt.fit(sample_corpus(), verbose=False)

    def test_save_embeddings_writes_metadata_payload(self):
        with TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "embeddings.pkl")
            topicgpt = self.build_topicgpt(working_directory=tmpdir)
            with patch(
                "topicgpt.ChromaEmbeddingSource.ChromaEmbeddingSource._create_client",
                return_value=FakeChromaClient(sample_chroma_records()),
            ):
                topicgpt.fit(sample_corpus(), verbose=False)
                topicgpt.save_embeddings(output_path)

            with open(output_path, "rb") as handle:
                payload = pickle.load(handle)

            self.assertEqual(payload["embedding_source"], "chromadb")
            self.assertEqual(payload["document_embeddings"].shape, (4, 3))
            self.assertEqual(payload["vocab_embeddings"], topicgpt.vocab_embeddings)
            topicgpt.close()
