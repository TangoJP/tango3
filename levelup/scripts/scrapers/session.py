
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
        """
        Session creation failure is handled by __init__()
        """
        Session = sessionmaker(bind=engine)
        session = Session()
        return session

    @staticmethod
    def _connection(engine):
        """
        Connection failure is handled by __init__()
        """
        connection = engine.connect()
        return connection

    def __init__(self, path_database):
        try:
            self.engine = create_engine(path_database)
            self.connection = self._connection(self.engine)
            self.session = self._session(self.engine)
        except Exception as e:
            print("OPERATION HALTED: SQLAlchemy session could not be created >> {}".format(e))

    def close_session(self):
        if self.session:
            self.session.close()
    
    def close_connection(self):
        if self.connection:
            self.connection.close()
    
    def close_all(self):
        self.close_connection()
        self.close_session()


class InitializeDatabase(SQLAlchemySession):
    def __init__(self, name, path_postgres):
        super().__init__(path_postgres)
        self.name = name
    
    def _create_tables(self):
        Base = declarative_base()
        Base.metadata.create_all(
            bind=self.engine, tables=[
                WordMetricsORM.__table__,
                SentenceMetricsORM.__table__, 
                DocumentMetricsORM.__table__
            ]
        )
    
    def _register_database(self, path_json=None):
        if path_json is not None:
            with open(path_json, 'rb') as infile:
                db_list = json.load(infile)
            
            t = dt.datetime.now()
            db_list[self.name] = {
                "date_created": str(t)
            }

            print(db_list)
            
            with open(path_json, 'w') as outfile:
                json.dump(db_list, outfile)

    def initialize(self, path_json=None):
        # self._create_database()
        self._create_tables()
        self._register_database(path_json)
        self.close_all()

class BaseScrapeSession(SQLAlchemySession):
    
    def __init__(self, 
                 path_database, 
                 path_mapper_vocab, 
                 path_manager,
                 documents_table_name='documents'):
        """
        INPUTS:
        =======
        path_database : str
            Path to the database the data are inserted into.
        path_mapper_vocab : str
            Path to the vocabulary mapper JSON file
        path_manager : str
            Path to the BBCEntryManager cache (pickle obj)
        documents_table_name : str
            Name of the table for documents in the database

        ATTRIBUTES:
        ===========
        manager : BBCEntryManager
            Manage feed entries to be scraped
        """
        # Initialize with SQLAlchemySession __init__()
        super().__init__(path_database)

        # Set paths for vocabulary mapper and entry_manager
        self.path_mapper_vocab = path_mapper_vocab
        self.path_manager = path_manager
        
        # Name for documents
        self.documents_table_name = documents_table_name

    # def _load_vocabulary_from_json(self, path_vocab):
    #     with open(self.path_mapper_vocab, 'rb') as infile:
    #         self.mapper_vocab = VocabularyMapper(json.load(infile))

    # def _load_vocabulary_from_postgres(self, words_db="words"):
    #     sql = "SELECT lemmatized_word, word_id FROM " + words_db + ";"
    #     df = pd.read_sql(sql, self.connection)
    #     vocab = df.set_index('lemmatized_word')['word_id'].to_dict()
    #     self.mapper_vocab = VocabularyMapper(vocab)

    def _get_next_docment_id(self):
        """
        Access the documents table in the database and queries the document_id
        of the last document inserted. Then adds 1 to it, so that next_id can
        be used to inser the next document.
        """
        query = "SELECT MAX(document_id) as document_id FROM %s" % self.documents_table_name
        try:
            result = self.engine.execute(query).first()
            self.next_id = result[0] + 1
        except:
            self.next_id = 1    # Needs to implement checker for whether the database was empty or the operation failed
