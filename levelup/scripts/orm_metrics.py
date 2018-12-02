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
    lemmatized_word = Column(String, default="")
    num_characters = Column(Integer, default=0)
    pos_tag = Column(String, default="")
    ent_type = Column(String, default="")
    # is_punct = Column(Boolean, default=False)
    # is_bracket = Column(Boolean, default=False)
    # is_quote = Column(Boolean, default=False)
    is_currency = Column(Boolean, default=False)
    prob = Column(Float, default=0.)
    difficulty = Column(Float, default=0.)
    date_added = Column(DateTime)
    date_updated = Column(DateTime)

    def __repr__(self):
        return "<WordMetricsORM(word_id={}, lemmatized_word='{}', pos_tag={}, ent_type={})>"\
                .format(self.word_id, self.lemmatized_word, self.pos_tag, self.ent_type)

    def initialize(self, token):
        lemma = token.lemma_
        self.lemmatized_word = lemma if lemma != '-PRON-' else token.text.lower()
        self.num_characters = len(self.lemmatized_word)
        self.pos_tag = token.tag_
        self.ent_type = token.ent_type_
        # self.is_punct = token.is_punct
        # self.is_bracket = token.is_bracket
        # self.is_quote = token.is_quote
        self.is_currency = token.is_currency
        self.prob = token.prob
        self.difficulty = 0
        self.date_added = dt.datetime.now()

class SentenceMetricsORM(ORMBase):
    __tablename__ = 'sentences'

    document_id = Column(Integer, ForeignKey("documents.document_id"))
    sentence_id = Column(Integer, primary_key=True)
    in_doc_sentence_index = Column(Integer, default=0)
    raw_text = Column(String)
    num_characters = Column(Integer)
    word_ids = Column(ARRAY(Integer))
    pos_tags = Column(ARRAY(String))
    ent_types = Column(ARRAY(String))
    pos_structure = Column(String, default=[])              # Use of part-of-speech structures
    relative_pronouns = Column(ARRAY(String), default=[])   # Use of relative pronouns
    tense = Column(String, default=[])                      # Tense of the sentence
    difficualty = Column(Float, default=0.)                 # Assigned measure of difficult        
    date_added = Column(DateTime)

    def __repr__(self):
        return "<SentenceMetricsORM(document_id={}, sentence_id={}, raw_text=\"{}\")>"\
                .format(self.document_id, self.sentence_id, self.raw_text)

    def initialize(self, sentence):
        self.raw_text = sentence.text
        self.num_characters = len(self.raw_text)
        self.word_ids = []
        self.pos_tags = []
        self.ent_types = []
        self.date_added = dt.datetime.now()
        self.pos_structure = []
        self.relative_pronouns = []
        self.tense = []
        self.date_added = dt.datetime.now()


class DocumentMetricsORM(ORMBase):
    __tablename__ = 'documents'

    document_id = Column(Integer, primary_key=True)
    title = Column(String, default="")
    authors = Column(ARRAY(String), default=[])
    categories = Column(ARRAY(String), default=[])
    source = Column(String, default="")
    document_url = Column(String, default="")
    num_characters = Column(Integer, default=0)    # w/o white spaces
    num_words = Column(Integer, default=0)
    num_sentences = Column(Integer, default=0)
    difficualty = Column(Float, default=0.)                 # Assigned measure of difficult        
    date_added = Column(DateTime)
    date_updated = Column(DateTime)

    def __repr__(self):
        return "<DocumentMetricsORM(document_id={}, title={}, source={}, num_words={})>"\
                .format(self.document_id, self.title, self.source, self.num_words)














if __name__ == "__main__":
    pass