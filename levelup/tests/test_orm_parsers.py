import unittest
import numpy as np
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
# from levelup.scripts.parsers import DocumentParser
from levelup.scripts.orm_parsers import DocumentORMParser
from levelup.scripts.orm_metrics import (
    WordMetricsORM, SentenceMetricsORM, DocumentMetricsORM)
from levelup.tests.create_pubmed_testset import create_pubmed_testset


class TestDocumentORMParser(unittest.TestCase):

    def setUp(self):
        testset = create_pubmed_testset()

        self.data_files = testset['document_paths']
        self.mapper_vocab = testset['mapper_vocab']
        self.cumu_vocab_counts = testset['cumu_vocab_counts']
        self.master_doc_freq = testset['doc_freq']

        engine = create_engine('postgresql+psycopg2://benkyo:study@127.0.0.1/levelup_test')
        Base = declarative_base()
        # Drop any previously created table
        Base.metadata.drop_all(
            bind=engine, tables=[
                WordMetricsORM.__table__,
                SentenceMetricsORM.__table__, 
                DocumentMetricsORM.__table__
            ]
        )
        # Then create a new one
        Base.metadata.create_all(
            bind=engine, tables=[
                WordMetricsORM.__table__,
                SentenceMetricsORM.__table__, 
                DocumentMetricsORM.__table__
            ]
        )
        self.Session = sessionmaker(bind=engine)

    def test_behavior(self):
        session = self.Session()

        for i, path in enumerate(self.data_files):
            with open(path, 'r') as infile:
                text = infile.read()
            doc_parser = DocumentORMParser(
                text, 
                i, 
                self.mapper_vocab, 
                self.cumu_vocab_counts, 
                session,
                model='en'
            )
            doc_parser.analyze()
            doc_parser.write2db(session)

        session.commit()

        self.assertEqual(len(self.cumu_vocab_counts), len(self.mapper_vocab))

        num_prints = 10

        print("="*15, "DocumentMetricsORM Objects", "="*15)
        for obj in session.query(DocumentMetricsORM).all()[:num_prints]:
            print(obj)
        
        print("="*15, "SentenceMetricsORM Objects", "="*15)
        for obj in session.query(SentenceMetricsORM).all()[:num_prints]:
            print(obj)
            # print('\t{}'.format(obj.noun_chunks))
        
        print("="*15, "WordMetricsORM Objects", "="*15)
        for obj in session.query(WordMetricsORM).all()[:num_prints]:
            print(obj)

        session.close()


if __name__ == "__main__":
    unittest.main()