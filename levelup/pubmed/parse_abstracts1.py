import unittest
import numpy as np
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import JSONDatabase
from levelup.scripts.orm_parsers import DocumentORMParser
from levelup.scripts.orm_metrics import (
    WordMetricsORM, SentenceMetricsORM, DocumentMetricsORM)
from levelup.tests.create_pubmed_testset import create_pubmed_testset

PATH_ROOT = 'levelup/pubmed/'
PATH_MAPPER_VOCAB = PATH_ROOT + 'mapper_vocabulary.json'
PATH_CUMU_VOCAB_COUNTS = PATH_ROOT + 'cumulative_vocab_counts.json'
PATH_DOCUMENT_FREQ = PATH_ROOT + 'document_frequency.json'

mapper_vocab = JSONDatabase(PATH_MAPPER_VOCAB, wrapper=VocabularyMapper)
mapper_vocab.data = VocabularyMapper({})
mapper_vocab.write()

cumu_vocab_counts = JSONDatabase(PATH_CUMU_VOCAB_COUNTS, wrapper=VocabularyCounter)
cumu_vocab_counts.data = VocabularyCounter({})
cumu_vocab_counts.write()

engine = create_engine('postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_abstracts1')
Base = declarative_base()

# Drop any previously created table
Base.metadata.drop_all(
    bind=engine, tables=[
        WordMetricsORM.__table__,
        SentenceMetricsORM.__table__, 
        DocumentMetricsORM.__table__
    ]
)

# Then create a new one
Base.metadata.create_all(
    bind=engine, tables=[
        WordMetricsORM.__table__,
        SentenceMetricsORM.__table__, 
        DocumentMetricsORM.__table__
    ]
)

Session = sessionmaker(bind=engine)
session = Session()

collection = pd.read_csv('levelup/data/raw_data/test/pubmed_abstracts1/abstracts1.csv')

for i, row in collection.iterrows():
    if type(row['abstract']) == str:
        doc_parser = DocumentORMParser(
            row['abstract'], 
            i, 
            mapper_vocab, 
            cumu_vocab_counts, 
            session,
            model='en'
        )
        doc_parser.metrics.title = row['title']
        doc_parser.metrics.source = row['source']
        doc_parser.metrics.authors = [row['PI']]

        doc_parser.analyze()
        doc_parser.write2db(session)







### END