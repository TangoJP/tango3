import datetime as dt
import psycopg2
import unittest
import spacy
from sqlalchemy import (create_engine, Column, 
    Integer, String, Boolean, DateTime, Float, TEXT)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from tangocollector.scripts.orm.metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)


class TestWordMetrics(unittest.TestCase):

    def setUp(self):
        engine = create_engine('postgresql+psycopg2://postgres:postgres@127.0.0.1/tangocollector_test')
        self.Session = sessionmaker(bind=engine)

        Base = declarative_base()
        # Drop any previously created table
        Base.metadata.drop_all(
            bind=engine, tables=[WordMetrics.__table__])
        # Then create a new one
        Base.metadata.create_all(
            bind=engine, tables=[WordMetrics.__table__])
        
        nlp=spacy.load('en')
        self.doc = nlp('It is nice to collect Dragon Balls, isn\'t it?')

    def test_insert_and_retrieve(self):
        print("="*15, "Testing WordMetrics", "="*15)

        session = self.Session()

        obj1 = WordMetrics(
            word_id = 0,
            lemmatized_word = "dragon",
            num_characters = 6,
            pos_tag = "NOUN",
            ent_type = None,
            is_punct = False,
            is_bracket = False,
            is_quote = False,
            is_currency = False,
            prob = 0.9,
            difficulty = 0.5,
            date_added = dt.datetime.now(),
            date_updated = dt.datetime.now()
        )
        obj2 = WordMetrics(
            word_id = 1,
            lemmatized_word = "ball",
            num_characters = 4,
            pos_tag = "NOUN",
            ent_type = None,
            is_punct = False,
            is_bracket = False,
            is_quote = False,
            is_currency = False,
            prob = 0.9,
            difficulty = 0.5,
            date_added = dt.datetime.now(),
            date_updated = dt.datetime.now()
        )
        obj3 = WordMetrics(
            word_id = 2,
            lemmatized_word = "Z",
            num_characters = 1,
            pos_tag = "NOUN",
            ent_type = None,
            is_punct = False,
            is_bracket = False,
            is_quote = False,
            is_currency = False,
            prob = 0.9,
            difficulty = 0.1,
            date_added = dt.datetime.now(),
            date_updated = dt.datetime.now()
        )

        obj4 = WordMetrics(word_id=3)
        obj4.lemmatized_word = "punch"
        obj4.pos_tag = "VERB"

        session.add(obj1)
        session.add(obj2)
        session.add(obj3)
        session.add(obj4)

        session.commit()

        first_obj = session.query(WordMetrics).filter_by(word_id=0).first()
        second_obj = session.query(WordMetrics).filter_by(word_id=1).first()
        third_obj = session.query(WordMetrics).filter_by(word_id=2).first()
        fourth_obj = session.query(WordMetrics).filter_by(word_id=3).first()

        print(first_obj)
        print(second_obj)
        print(third_obj)
        print(fourth_obj)

        session.close()

    def test_attribute_assignments(self):
        print("="*15, "Testing WordMetrics.initialize()", "="*15)

        session = self.Session()

        for i, token in enumerate(self.doc):
            obj = WordMetrics(word_id=i+10)
            obj.initialize(token)
            session.add(obj)
        session.commit()

        objs = session.query(WordMetrics).all()
        for obj in objs:
            print(obj)

        session.close()

class TestSentenceAndDocORM(unittest.TestCase):

    def setUp(self):
        engine = create_engine('postgresql+psycopg2://benkyo:study@127.0.0.1/tangocollector_test')
        self.Session = sessionmaker(bind=engine)

        self.Base = declarative_base()
        # Drop any previously created table
        self.Base.metadata.drop_all(
            bind=engine, tables=[SentenceMetrics.__table__, DocumentMetrics.__table__])
        # Then create a new one
        self.Base.metadata.create_all(
            bind=engine, tables=[SentenceMetrics.__table__, DocumentMetrics.__table__])

    def test_insert_and_retrieve(self):
        print("="*15, "Testing DocumentMetrics & SentenceMetrics", "="*15)

        session = self.Session()

        doc0 = DocumentMetrics(document_id=0)
        session.add(doc0)

        doc_obj = session.query(DocumentMetrics).filter_by(document_id=0).first()
        print(doc_obj)


        obj1 = SentenceMetrics(
            document_id = 0,
            # sentence_id = 0,
            in_doc_sentence_index = 0,
            raw_text = 'Collect Dragon Balls!'
        )

        obj2 = SentenceMetrics(
            document_id = 0,
            # sentence_id = 1,
            in_doc_sentence_index = 1,
            raw_text = 'Meet kame-sennin.'
        )

        obj3 = SentenceMetrics(document_id=0)
        # obj3.sentence_id = 2
        obj3.in_doc_sentence_index = 2
        obj3.raw_text = 'Goku can fly.'
        
        session.add(obj1)
        session.add(obj2)
        session.add(obj3)

        session.commit()

        for obj in session.query(SentenceMetrics).all():
            print(obj)

        session.close()







if __name__ == "__main__":
    unittest.main()


### END