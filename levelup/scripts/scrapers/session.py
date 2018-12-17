
import sqlalchemy
import json
import pandas as pd
import datetime as dt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from levelup.scripts.orm.metrics import (
    WordMetricsORM, SentenceMetricsORM, DocumentMetricsORM)
from levelup.scripts.vocabulary import VocabularyMapper


class SQLAlchemySession:
    @staticmethod
    def _session(engine):
        Session = sessionmaker(bind=engine)
        session = Session()
        return session

    def __init__(self, path_database):
        try:
            self.engine = create_engine(path_database)
            self.connection = self.engine.connect()
            self.session = self._session(self.engine)
        except Exception as e:
            print("SQLAlchemy session could not be created: {}".format(e))


class InitializeDatabase(SQLAlchemySession):
    def __init__(self, name, path_postgres):
        super().__init__(path_postgres)
        self.name = name
    
    def _create_database(self):
        sql = "CREATE DATABASE %s;" % self.name
        self.connection.execute(sql)
    
    def _create_tables(self):
        Base = declarative_base()
        Base.metadata.create_all(
            bind=self.engine, tables=[
                WordMetricsORM.__table__,
                SentenceMetricsORM.__table__, 
                DocumentMetricsORM.__table__
            ]
        )
    
    def _register_database(self, path_json):
        with open(path_json, 'rb') as infile:
            db_list = json.load(infile)
        
        db_list[self.name] = {
            "date_created": dt.datetime.now()
        }

        with open(path_json, 'w') as outfile:
            json.dump(db_list, outfile)

    def initialize(self):
        self._create_database()
        self._create_tables()
        # self._register_database()


class ScrapeSession(SQLAlchemySession):
    
    def __init__(self, scraper, path_database):
        super().__init__(path_database)
        self.scraper = scraper
        

    def _load_vocabulary_from_json(self, path_vocab):
        with open(path_vocab, 'rb') as infile:
            self.mapper_vocab = VocabularyMapper(json.load(infile))

    def _load_vocabulary_from_postgres(self, words_db="words"):
        sql = "SELECT lemmatized_word, word_id FROM " + words_db + ";"
        df = pd.read_sql(sql, self.connection)
        vocab = df.set_index('lemmatized_word')['word_id'].to_dict()
        self.mapper_vocab = vocab

    