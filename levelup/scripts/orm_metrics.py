from sqlalchemy import (create_engine, Column, 
    Integer, String, Boolean, DateTime, Float, TEXT)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime as dt
import psycopg2

ORMBase = declarative_base()

class WordMetricsORM(ORMBase):
    __tablename__ = 'words'

    word_id = Column(Integer, primary_key=True)
    lemmatized_word = Column(String)
    num_characters = Column(Integer)
    pos_tag = Column(String)
    ent_type = Column(String)
    is_punct = Column(Boolean)
    is_bracket = Column(Boolean)
    is_quote = Column(Boolean)
    is_currency = Column(Boolean)
    prob = Column(Float)
    difficulty = Column(Float)
    date_added = Column(DateTime)
    date_updated = Column(DateTime)

    def __repr__(self):
        return "<WordMetricsORM(word_id={:d}, lemmatized_word=\'{:s}\', pos_tag={}, ent_type={})>"\
                .format(self.word_id, self.lemmatized_word, self.pos_tag, self.ent_type)


class SentenceMetricsORM(ORMBase):
    __tablename__ = 'sentences'

    pass

















if __name__ == "__main__":
    pass