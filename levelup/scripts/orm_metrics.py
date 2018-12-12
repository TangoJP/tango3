from sqlalchemy import (create_engine, Column, 
    Integer, String, Boolean, DateTime, Float, TEXT, ARRAY, ForeignKey)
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
    num_appearance_cumulative = Column(Integer)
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
        return "<WordMetricsORM(word_id={}, lemmatized_word='{}', pos_tag={}, ent_type={})>"\
                .format(self.word_id, self.lemmatized_word, self.pos_tag, self.ent_type)

    def initialize(self, token):
        lemma = token.lemma_
        self.lemmatized_word = lemma if lemma != '-PRON-' else token.text.lower()
        self.num_characters = len(self.lemmatized_word)
        self.num_appearance_cumulative = 0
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

class SentenceMetricsORM(ORMBase):
    __tablename__ = 'sentences'

    document_id = Column(Integer, ForeignKey("documents.document_id"))
    sentence_id = Column(Integer, primary_key=True)
    in_doc_sentence_index = Column(Integer, default=0)
    raw_text = Column(String)
    num_characters = Column(Integer)
    word_ids = Column(ARRAY(Integer))
    noun_chunks = Column(ARRAY(String))
    pos_tags = Column(ARRAY(String))
    ent_types = Column(ARRAY(String))
    pos_structure = Column(String)              # Use of part-of-speech structures
    relative_pronouns = Column(ARRAY(String))   # Use of relative pronouns
    tense = Column(String)                      # Tense of the sentence
    difficualty = Column(Float, default=0.)                 # Assigned measure of difficult        
    date_added = Column(DateTime)

    def __repr__(self):
        return "<SentenceMetricsORM(document_id={}, sentence_id={}, raw_text=\"{}\")>"\
                .format(self.document_id, self.sentence_id, self.raw_text)

    def initialize(self, sentence):
        self.raw_text = sentence.text
        self.num_characters = len(self.raw_text)
        self.word_ids = []
        self.noun_chunks = []
        self.pos_tags = []
        self.ent_types = []
        self.date_added = dt.datetime.now()
        self.pos_structure = []
        self.relative_pronouns = []
        self.tense = ""
        self.date_added = dt.datetime.now()


class DocumentMetricsORM(ORMBase):
    __tablename__ = 'documents'

    document_id = Column(Integer, primary_key=True)
    title = Column(String)
    authors = Column(ARRAY(String))
    categories = Column(ARRAY(String))
    source = Column(String)
    document_url = Column(String)
    num_characters = Column(Integer)    # w/o white spaces
    num_words = Column(Integer)
    num_sentences = Column(Integer)

    difficualty = Column(Float)                 # Assigned measure of difficult    

    date_added = Column(DateTime)
    date_updated = Column(DateTime)

    num_sv = Column(Integer)
    num_svc = Column(Integer)
    num_svo = Column(Integer)
    num_svoo = Column(Integer)
    num_svoc = Column(Integer)

    num_which = Column(Integer)
    num_that = Column(Integer)
    num_where = Column(Integer)
    num_when = Column(Integer)
    num_whom = Column(Integer)
    num_why = Column(Integer)
    num_how = Column(Integer)

    num_present_perfect = Column(Integer)
    num_present_perfect_continuous = Column(Integer)
    num_past_perfect = Column(Integer)
    num_past_perfect_continuous = Column(Integer)
    num_future_continuous = Column(Integer)
    num_future_perfect = Column(Integer)
    num_future_perfect_continuous = Column(Integer)

    def __repr__(self):
        return "<DocumentMetricsORM(document_id={}, title={}, source={}, date_added={})>"\
                .format(self.document_id, self.title, self.source, self.date_added)

    def initialize(self):
        self.title = ""
        self.authors = []
        self.categories = []
        self.source = ""
        self.document_url = ""
        self.num_characters = 0
        self.num_words = 0
        self.num_sentences = 0

        # Difficulty of the document to be assinged later
        self.difficualty = 0.

        # Date related info
        self.date_added = dt.datetime.now()
        self.date_updated = dt.datetime.now()

        # Number of each sentence structure appeared
        self.num_sv = 0
        self.num_svc = 0
        self.num_svo = 0
        self.num_svoo = 0
        self.num_svoc = 0

        # Number of each relative pronoun appeared
        self.num_which = 0     # the book which I bought
        self.num_that = 0      # the person that I saw
        self.num_where = 0     # the place where...
        self.num_when = 0      # the time when...
        self.num_whom = 0      # to whom...
        self.num_why = 0       # the reason why...
        self.num_how = 0        # the way how...

        # Number of each tense appeared
        self.num_present_perfect = 0               # I have finished...
        self.num_present_perfect_continuous = 0    # It's been raining
        self.num_past_perfect = 0                  # I had done...
        self.num_past_perfect_continuous = 0       # I had been reading...
        self.num_future_continuous = 0             # I will be doing...
        self.num_future_perfect = 0                # I will have finished... by...
        self.num_future_perfect_continuous = 0      # I will ahve been reading for...

        












if __name__ == "__main__":
    pass