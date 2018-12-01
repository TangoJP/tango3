import unittest
import numpy as np
import pandas as pd
from levelup.scripts.parsers import DocumentParser
from levelup.tests.create_pubmed_testset import create_pubmed_testset


class TestDocumentParser(unittest.TestCase):

    def setUp(self):
        testset = create_pubmed_testset()

        self.data_files = testset['document_paths']
        self.db_documents = testset['db_documents']
        self.db_sents = testset['db_sents']
        self.db_words = testset['db_words']
        self.mapper_vocab = testset['mapper_vocab']
        self.cumu_vocab_counts = testset['cumu_vocab_counts']
        self.master_doc_freq = testset['doc_freq']

    def test_behavior(self):
        for i, path in enumerate(self.data_files):
            with open(path, 'r') as infile:
                text = infile.read()
            doc_parser = DocumentParser(
                text, i, self.mapper_vocab, self.cumu_vocab_counts, self.db_words, self.db_sents)
            
            doc_parser.analyze()
            doc_parser.write2csvdb(self.db_documents)

            # print('='*20, path, '='*20)
            # for k, v in doc_parser.to_dict().items():
            #     print("{}: {}".format(k, v))
            # print('\n')

        self.assertEqual(len(self.cumu_vocab_counts), len(self.mapper_vocab))
        self.assertEqual(len(self.db_words), len(self.mapper_vocab))
        self.assertEqual(len(self.data_files), len(self.db_documents))
        self.assertEqual(len(self.db_sents), np.sum(self.db_documents.df['num_sentences']))

        print('Vocabulary (length={:d}):'.format(len(self.mapper_vocab)))
        print(self.mapper_vocab.data)
        print('\n')

        print('Cumulative Vocabulary Counts (length={:d}):'.format(len(self.cumu_vocab_counts)))
        print(self.cumu_vocab_counts.data)
        print('\n')

        print('Word Database (length={:d}) (unique words={:d}):'\
            .format(len(self.db_words), int(self.db_words.df['word_id'].nunique())))
        print(self.db_words.df[['word_id', 'lemmatized_word', 'pos_tag', 'ent_type', 'date_added']])
        print('\n')

        print('Sentence Database (length={:d})'.format(len(self.db_sents)))
        print(self.db_sents.df[['document_id', 'sentence_id', 'raw_text', 'word_ids']])
        print('\n')

        print('Document Database (length={:d})'.format(len(self.db_sents)))
        print(self.db_documents.df[['document_id', 'num_words', 'num_sentences', 'date_added']])
        print('\n')





if __name__ == "__main__":
    unittest.main()