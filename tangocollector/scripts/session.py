
import sqlalchemy
import json
import time
import pandas as pd
import datetime as dt
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from tangocollector.scripts.orms import (
    WordMetrics, SentenceMetrics, DocumentMetrics, NounChunkMetrics,
    WordAppearance, NounChunkAppearance)
from tangocollector.scripts.vocabulary import VocabularyMapper, NounChunkMapper


class SQLAlchemySession:
    @staticmethod
    def _session(engine):
        """
        Method for creating a SQLAlchemy Session obj. Session creation 
        failure is handled by __init__()
        """
        Session = sessionmaker(bind=engine)
        session = Session()
        return session

    @staticmethod
    def _connection(engine):
        """
        Method for creating a SQLAlchemy connection obj. Connection failure is 
        handled by __init__()
        """
        connection = engine.connect()
        return connection

    def __init__(self, path_database):
        """
        INPUT/ATTRIBUTES:
        =================
        path_database : str
            PATH to the database
        engine : SQLAlchemy engine obj
            engine for the database
        connection : SQLAlchemy connection obj
            connection using the engine
        session : SQLAlchemy session obj
            session using the engine
        """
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
    
    def get_table_names(self):
        inspector = inspect(self.engine)
        return inspector.get_table_names()


class InitializeDatabase(SQLAlchemySession):
    """
    This class should be created whenever a new database using Word, Sentence,
    and DocumentMetrics (and their corresponding parsers) are to be used.
    It implements methods to create the words, sentences, and documents tables
    on the database, and stores meta-info in a JSON file.
    """
    def __init__(self, name, path_postgres):
        super().__init__(path_postgres)
        self.name = name
    
    def _create_tables(self):
        """
        Create the three tables on the database.
        """
        Base = declarative_base()
        Base.metadata.create_all(
            bind=self.engine, tables=[
                WordMetrics.__table__,
                SentenceMetrics.__table__, 
                DocumentMetrics.__table__,
                NounChunkMetrics.__table__,
                WordAppearance.__table__,
                NounChunkAppearance.__table__
            ]
        )
    
    def _register_database(self, path_json=None):
        """
        Writes the information of the new database in a JSON file that keeps
        track of databases.
        """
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

    def _check_if_tables_exist(self):
        words_exists = self.engine.dialect.has_table(self.engine, 'words')
        sentences_exists = self.engine.dialect.has_table(self.engine, 'sentences')
        documents_exists = self.engine.dialect.has_table(self.engine, 'documents')

        if words_exists and sentences_exists and documents_exists:
            return True
        else:
            return False

    def initialize(self, path_json=None):
        # Initialize if any table missing
        if not self._check_if_tables_exist():
            self._create_tables()
            self._register_database(path_json)
        else:
            print("words, sentences, documents tables already exist...")
            print("Closing InitializeDatabase session...")
        self.close_all()


class ScrapeSession(SQLAlchemySession):
    """
    A class for a scraping session. It 1) establish connection/session to/with
    the database, 2) Gets the last document_id from the last scraping session,
    3) Iterate throgh the EntryManger as the scraped docs are parsed into the
    database via ORM.

    *** METHOD FOR LOADING VOCABULARY TO BE IMPLEMENTED.
    """
    def __init__(self, 
                 path_database,
                 entry_manager,
                 documents_table_name='documents', 
                 wait=2):
        """
        INPUTS:
        =======
        path_database : str
            Path to the database the data are inserted into.
        path_mapper_vocab : str
            Path to the vocabulary mapper JSON file
        entry_manager : EnetryManager obj
            BaseEntryManager obj
        documents_table_name : str
            Name of the table for documents in the database

        ATTRIBUTES:
        ===========
        manager : BBCEntryManager
            Manage feed entries to be scraped
        """
        # Initialize with SQLAlchemySession __init__()
        super().__init__(path_database)
        
        # Load BBCEntryManager and update
        print("Loading and updating EntryManager...")
        self.manager = entry_manager
        self.manager.load_status()
        self.manager.update()
        self.manager.check_status()
        
        # Name for documents
        self.documents_table_name = documents_table_name

        # Wait time between accessing server
        self.wait = wait

    def _load_vocabulary_from_postgres(self, words_db="words"):
        sql = "SELECT lemmatized_word, word_id FROM " + words_db + ";"
        df = pd.read_sql(sql, self.connection)
        vocab = df.set_index('lemmatized_word')['word_id'].to_dict()
        self.mapper_vocab = VocabularyMapper(vocab)

    def _load_noun_chunks_from_postgres(self, noun_chunk_db="noun_chunks"):
        sql = "SELECT noun_chunk, noun_chunk_id FROM " + noun_chunk_db + ";"
        df = pd.read_sql(sql, self.connection)
        vocab = df.set_index('noun_chunk')['noun_chunk_id'].to_dict()
        self.mapper_noun_chunks = NounChunkMapper(vocab)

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

    def scrape(self):
        """
        Iterates over the queue in the entry manager. Each entry is scraped 
        and the inserted into the documents table in the database. During the
        insertion, DocumentsORMParser will parse the document and sends out
        parsed data into words and sentences tables as well.

        Note: It iterates over queued IDs instead of dictionary itself, because
        the dictionary (manager.queue) is being updated as iteratoration proceeds.
        """
        # Load vocabulary and noun_chunks
        self._load_vocabulary_from_postgres(words_db="words")
        self._load_noun_chunks_from_postgres(noun_chunk_db="noun_chunks")
        
        # Assign self.next_id
        self._get_next_docment_id()

        # Scrape and map to DB using ORM
        counter = 0
        if self.next_id:
            ids_queued = list(self.manager.queued.keys())
            for i, id_ in enumerate(ids_queued):
                print("Processing {}...".format(id_))
                entry = self.manager.queued[id_]
                entry.parse_page()
                entry.map2orm(i + self.next_id, self)#, self.path_mapper_vocab)
                self.manager.mark_as_checked(id_)
                counter += 1
                time.sleep(self.wait)
        else:
            raise AttributeError("\
                ScrapeSession._get_next_docment_id() returned None. \
                Check the name of the database and make sure 'document_id exists.'" )

        print("{} entries scraped.".format(counter))

        # Save the manager status and close the session
        self.manager.check_status()
        self.manager.save_status()
        self.session.close_all()
        print("...Session closed.")