
import pandas as pd
import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from levelup.scripts.orm.metrics import (
    WordMetricsORM, SentenceMetricsORM, DocumentMetricsORM)



class ScrapeSession:
    @staticmethod
    def _session(engine):
        Session = sessionmaker(bind=engine)
        session = Session()
        return session

    def __init__(self, scraper, db_location):
        self.scraper = scraper
        self.engine = create_engine(db_location)
        self.connection = self.engine.connect()
        self.session = self._session(self.engine)

    def _load_vocabulary(self, words_db="words"):
        sql = "SELECT lemmatized_word, word_id FROM " + words_db + ";"
        df = pd.read_sql(sql, self.connection)
        vocab = df.set_index('lemmatized_word')['word_id'].to_dict()
        self.vocab = vocab

    