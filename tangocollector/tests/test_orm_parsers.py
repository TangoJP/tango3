import unittest
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from tangocollector.scripts.parsers import DocumentParser
from tangocollector.scripts.orms import (
    WordMetrics, SentenceMetrics, DocumentMetrics)
from tangocollector.tests.create_pubmed_testset import create_pubmed_testset

PATH_TESTDATA_ROOT = 'tangocollector/tests/test_data/'
PATH_MAPPER_VOCAB = PATH_TESTDATA_ROOT + 'mapper_vocabulary.json'


class TestDocumentParser(unittest.TestCase):

    def setUp(self):
        testset = create_pubmed_testset()

        self.data_files = testset['document_paths']
        self.mapper_vocab = testset['mapper_vocab']

        engine = create_engine('postgresql+psycopg2://benkyo:study@127.0.0.1/tangocollector_test')
        Base = declarative_base()
        # Drop any previously created table
        Base.metadata.drop_all(
            bind=engine, tables=[
                WordMetrics.__table__,
                SentenceMetrics.__table__, 
                DocumentMetrics.__table__
            ]
        )
        # Then create a new one
        Base.metadata.create_all(
            bind=engine, tables=[
                WordMetrics.__table__,
                SentenceMetrics.__table__, 
                DocumentMetrics.__table__
            ]
        )
        self.Session = sessionmaker(bind=engine)

    def test_behavior(self):
        session = self.Session()

        for i, path in enumerate(self.data_files):
            with open(path, 'r') as infile:
                text = infile.read()
            doc_parser = DocumentParser(
                text, 
                i, 
                PATH_MAPPER_VOCAB, 
                session,
                model='en'
            )
            doc_parser.analyze()
            doc_parser.write2db(session)

        session.commit()

        num_prints = 10

        print("="*15, "DocumentMetrics Objects", "="*15)
        for obj in session.query(DocumentMetrics).all()[:num_prints]:
            print(obj)
        
        print("="*15, "SentenceMetrics Objects", "="*15)
        for obj in session.query(SentenceMetrics).all()[:num_prints]:
            print(obj)
            # print('\t{}'.format(obj.noun_chunks))
        
        print("="*15, "WordMetrics Objects", "="*15)
        for obj in session.query(WordMetrics).all()[:num_prints]:
            print(obj)

        session.close()


if __name__ == "__main__":
    unittest.main()