import datetime as dt
import psycopg2
import unittest
from sqlalchemy import (create_engine, Column, 
    Integer, String, Boolean, DateTime, Float, TEXT)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from levelup.scripts.orm_metrics import WordMetricsORM


class TestWordMetricsORM(unittest.TestCase):

    def setUp(self):
        engine = create_engine('postgresql+psycopg2://benkyo:study@127.0.0.1/levelup_test')
        self.Session = sessionmaker(bind=engine)

        self.Base = declarative_base()
        # Drop any previously created table
        self.Base.metadata.drop_all(
            bind=engine, tables=[WordMetricsORM.__table__])
        # Then create a new one
        self.Base.metadata.create_all(
            bind=engine, tables=[WordMetricsORM.__table__])

    def test_insert_and_retrieve(self):
        session = self.Session()

        obj1 = WordMetricsORM(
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
        obj2 = WordMetricsORM(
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
        obj3 = WordMetricsORM(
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
        
        session.add(obj1)
        session.add(obj2)
        session.add(obj3)

        first_obj = session.query(WordMetricsORM).filter_by(word_id=0).first()
        second_obj = session.query(WordMetricsORM).filter_by(word_id=1).first()
        third_obj = session.query(WordMetricsORM).filter_by(word_id=1).first()

        print(first_obj)
        print(second_obj)
        print(third_obj)

        session.commit()



if __name__ == "__main__":
    unittest.main()


### END