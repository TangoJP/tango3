import datetime as dt
from collections import Counter
from sqlalchemy import (create_engine, Column, 
    Integer, String, Boolean, DateTime, Float, TEXT, ARRAY, JSON, ForeignKey)
from sqlalchemy.ext.declarative import declarative_base

ORMBase = declarative_base()


class WordMetrics(ORMBase):
    __tablename__ = 'words'

    word_id = Column(Integer, primary_key=True)
    lemmatized_word = Column(String)
    num_characters = Column(Integer)
    num_appearance_cumulative = Column(Integer)
    # num_appearance_last_week = Column(Integer)
    # num_appearance_last_month = Column(Integer)
    # num_appearance_last_three_months = Column(Integer)
    # num_appearance_last_year = Column(Integer)
    pos_tag = Column(String)
    ent_type = Column(String)
    is_stop = Column(Boolean)
    # is_punct = Column(Boolean, default=False)
    # is_bracket = Column(Boolean, default=False)
    # is_quote = Column(Boolean, default=False)
    is_currency = Column(Boolean, default=False)
    prob = Column(Float, default=0.)
    difficulty = Column(Float, default=0.)
    date_added = Column(DateTime)
    last_appearance = Column(DateTime)

    def __repr__(self):
        return "<WordMetrics(word_id={}, lemmatized_word='{}', pos_tag={}, ent_type={})>"\
                .format(self.word_id, self.lemmatized_word, self.pos_tag, self.ent_type)

    def initialize(self, token):
        lemma = token.lemma_
        self.lemmatized_word = lemma if lemma != '-PRON-' else token.text.lower()
        self.num_characters = len(self.lemmatized_word)
        self.num_appearance_cumulative = 0
        # self.num_appearance_last_week = 0
        # self.num_appearance_last_month = 0
        # self.num_appearance_last_three_months = 0
        # self.num_appearance_last_year = 0
        self.pos_tag = token.tag_
        self.ent_type = token.ent_type_
        self.is_stop = token.is_stop
        # self.is_punct = token.is_punct
        # self.is_bracket = token.is_bracket
        # self.is_quote = token.is_quote
        self.is_currency = token.is_currency
        self.prob = token.prob
        self.difficulty = 0
        self.date_added = dt.datetime.now()
        self.last_appearance = dt.datetime.now()


class SentenceMetrics(ORMBase):
    __tablename__ = 'sentences'

    document_id = Column(Integer, ForeignKey("documents.document_id"))
    sentence_id = Column(Integer, primary_key=True)
    in_doc_index = Column(Integer, default=0)
    raw_text = Column(String)
    num_characters = Column(Integer)
    num_words = Column(Integer)
    word_ids = Column(ARRAY(Integer))
    noun_chunk_ids = Column(ARRAY(String))
    pos_tags = Column(ARRAY(String))
    ent_types = Column(ARRAY(String))
    pos_structure = Column(String)              # Use of part-of-speech structures
    relative_pronouns = Column(ARRAY(String))   # Use of relative pronouns
    tense = Column(ARRAY(String))                      # Tense of the sentence
    difficulty = Column(Float, default=0.)                 # Assigned measure of difficult        
    date_added = Column(DateTime)

    def __repr__(self):
        return "<SentenceMetrics(document_id={}, sentence_id={}, raw_text=\"{}\")>"\
                .format(self.document_id, self.sentence_id, self.raw_text)

    def initialize(self, sentence):
        self.raw_text = sentence.text
        self.num_characters = len(self.raw_text)
        self.num_words = 0
        self.word_ids = []
        self.noun_chunk_ids = []
        self.pos_tags = []
        self.ent_types = []
        self.date_added = dt.datetime.now()
        self.pos_structure = []
        self.relative_pronouns = []
        self.tense = []
        self.date_added = dt.datetime.now()


class DocumentMetrics(ORMBase):
    __tablename__ = 'documents'

    document_id = Column(Integer, primary_key=True)
    title = Column(String)
    authors = Column(ARRAY(String))
    categories = Column(ARRAY(String))
    source = Column(String)
    document_url = Column(String)
    doi = Column(String)

    num_characters = Column(Integer)    # w/o white spaces
    num_words = Column(Integer)
    num_sentences = Column(Integer)
    
    difficulty = Column(Float)                 # Assigned measure of difficult    

    date_added = Column(DateTime)
    date_updated = Column(DateTime)

    # Counter Objects as JSON
    word_counter = Column(JSON)
    noun_chunk_counter = Column(JSON)
    pos_structure_counter = Column(JSON)
    relative_pronoun_counter = Column(JSON)
    tense_counter = Column(JSON)

    def __repr__(self):
        return "<DocumentMetrics(document_id={}, title={}, source={}, date_added={})>"\
                .format(self.document_id, self.title, self.source, self.date_added)

    def initialize(self):
        self.title = ""
        self.authors = []
        self.categories = []
        self.source = ""
        self.document_url = ""
        self.doi = ""
        
        self.num_characters = 0
        self.num_words = 0
        self.num_sentences = 0

        # Difficulty of the document to be assinged later
        self.difficulty = 0.

        # Date related info
        self.date_added = dt.datetime.now()
        self.date_updated = dt.datetime.now()

        # Counters
        self.word_counter = {}
        self.noun_chunk_counter = {}
        self.pos_structure_counter = {}
        self.relative_pronoun_counter = {}
        self.tense_counter = {}


class NounChunkMetrics(ORMBase):
    __tablename__ = 'noun_chunks'

    noun_chunk_id = Column(Integer, primary_key=True)
    noun_chunk = Column(String)
    num_appearance_cumulative = Column(Integer)
    # num_appearance_last_week = Column(Integer)
    # num_appearance_last_month = Column(Integer)
    # num_appearance_last_three_months = Column(Integer)
    # num_appearance_last_year = Column(Integer)
    difficulty = Column(Float, default=0.)
    date_added = Column(DateTime)
    last_appearance = Column(DateTime)

    def __repr__(self):
        return "<NounChunkMetrics(word_id={}, noun_chunk='{}')>"\
                .format(self.noun_chunk_id, self.noun_chunk)

    def initialize(self, noun_chunk):
        self.noun_chunk = noun_chunk
        self.num_appearance_cumulative = 0
        # self.num_appearance_last_week = 0
        # self.num_appearance_last_month = 0
        # self.num_appearance_last_three_months = 0
        # self.num_appearance_last_year = 0
        self.difficulty = 0
        self.date_added = dt.datetime.now()
        self.last_appearance = dt.datetime.now()


class WordAppearance(ORMBase):
    __tablename__ = 'word_appearance'

    serial_id = Column(Integer, primary_key=True)
    word_id = Column(Integer, ForeignKey("words.word_id"))
    sentence_id = Column(Integer, ForeignKey("sentences.sentence_id"))
    date_appearance = Column(DateTime)      # Record just dates
    # num_appearance = Column(Integer)        # number of appearance for that date

    def register(self, word_id, sentence_id):
        self.word_id = word_id
        self.sentence_id = sentence_id
        self.date_appearance = dt.datetime.now()
        # self.num_appearance = 1


class NounChunkAppearance(ORMBase):
    __tablename__ = 'noun_chunk_appearance'

    serial_id = Column(Integer, primary_key=True)
    noun_chunk_id = Column(Integer, ForeignKey("noun_chunks.noun_chunk_id"))
    sentence_id = Column(Integer, ForeignKey("sentences.sentence_id"))
    date_appearance = Column(DateTime)      # Record just dates
    # num_appearance = Column(Integer)        # number of appearance for that date

    def register(self, noun_chunk_id, sentence_id):
        self.noun_chunk_id = noun_chunk_id
        self.sentence_id = sentence_id
        self.date_appearance = dt.datetime.now()
        # self.num_appearance = 1