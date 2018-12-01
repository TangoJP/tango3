import numpy as np
import pandas as pd
import spacy
import json
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)
from levelup.scripts.parsers import WordParser, SentenceParser, DocumentParser
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import CSVDatabase, JSONDatabase

PATH_DATA_ROOT = 'levelup/tests/test_data/'
PATH_DB_DOCUMENTS = PATH_DATA_ROOT + 'db_documents.csv'
PATH_DB_SENTENCES = PATH_DATA_ROOT + 'db_sentences.csv'
PATH_DB_WORDS = PATH_DATA_ROOT + 'db_words.csv'
PATH_MAPPER_VOCAB = PATH_DATA_ROOT + 'mapper_vocabulary.json'
PATH_CUMU_VOCAB_COUNTS = PATH_DATA_ROOT + 'cumulative_vocab_counts.json'
PATH_DOCUMENT_FREQ = PATH_DATA_ROOT + 'document_frequency.json'

DATA_DIR_ROOT = 'levelup/data/raw_data/test/pubmed/'
data_files = [
    'pmid17893233.txt', 'pmid20696938.txt', 'pmid23349462.txt',  
    'pmid28624666.txt', 'pmid19153223.txt', 'pmid23066834.txt',
    'pmid27697840.txt', 'pmid29374059.txt']

# Load databases
global db_documents
global db_sents
global db_words
db_documents = CSVDatabase(PATH_DB_DOCUMENTS)
db_sents = CSVDatabase(PATH_DB_SENTENCES)
db_words = CSVDatabase(PATH_DB_WORDS)

# Load vocabulary mapper
mapper_vocab = JSONDatabase(PATH_MAPPER_VOCAB, wrapper=VocabularyMapper)
mapper_vocab.data = VocabularyMapper({})

# Load vocabulary mapper
cumu_vocab_counts = JSONDatabase(PATH_CUMU_VOCAB_COUNTS, wrapper=VocabularyCounter)
cumu_vocab_counts.data = VocabularyCounter({})

# Load Document Frequency master file
with open(PATH_DOCUMENT_FREQ, 'rb') as infile:
    master_doc_freq = json.load(infile)


for i, f in enumerate(data_files):
    path = DATA_DIR_ROOT + f
    with open(path, 'r') as infile:
        text = infile.read()
    doc_parser = DocumentParser(
        text, i, mapper_vocab, cumu_vocab_counts, db_words, db_sents)
    
    doc_parser.analyze()
    doc_parser.write2csvdb(db_documents)

    print('='*20, f, '='*20)
    for k, v in doc_parser.to_dict().items():
        print("{}: {}".format(k, v))
    print('\n')

print('Vocabulary (length={:d}):'.format(len(mapper_vocab)))
print(mapper_vocab.data)
print('\n')

print('Cumulative Vocabulary Counts (length={:d}):'.format(len(cumu_vocab_counts)))
print(cumu_vocab_counts.data)
print('\n')

print('Word Database (length={:d}) (unique words={:d}):'\
    .format(len(db_words), int(db_words.df['word_id'].nunique())))
print(db_words.df[['word_id', 'lemmatized_word', 'pos_tag', 'ent_type', 'date_added']])
print('\n')

print('Sentence Database (length={:d})'.format(len(db_sents)))
print(db_sents.df[['document_id', 'sentence_id', 'raw_text', 'word_ids']])
print('\n')

