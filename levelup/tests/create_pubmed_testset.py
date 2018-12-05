import pandas as pd
import json
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import CSVDatabase, JSONDatabase
from levelup.tests.create_empty_dbs import create_empty_csvdbs, create_empty_jsondbs

PATH_TESTDATA_ROOT = 'levelup/tests/test_data/'
PATH_DB_DOCUMENTS = PATH_TESTDATA_ROOT + 'db_documents.csv'
PATH_DB_SENTENCES = PATH_TESTDATA_ROOT + 'db_sentences.csv'
PATH_DB_WORDS = PATH_TESTDATA_ROOT + 'db_words.csv'
PATH_MAPPER_VOCAB = PATH_TESTDATA_ROOT + 'mapper_vocabulary.json'
PATH_CUMU_VOCAB_COUNTS = PATH_TESTDATA_ROOT + 'cumulative_vocab_counts.json'
PATH_DOCUMENT_FREQ = PATH_TESTDATA_ROOT + 'document_frequency.json'
DATA_DIR_ROOT = 'levelup/data/raw_data/test/pubmed_small/'

# create list of paths for document files
data_files = [
    'pmid17893233.txt', 'pmid20696938.txt', 'pmid23349462.txt',  
    'pmid28624666.txt', 'pmid19153223.txt', 'pmid23066834.txt',
    'pmid27697840.txt', 'pmid29374059.txt']
data_file_paths = [DATA_DIR_ROOT + path for path in data_files]

# Initialize / empty the test database files
create_empty_csvdbs(PATH_DB_WORDS, PATH_DB_SENTENCES, PATH_DB_DOCUMENTS)
create_empty_jsondbs(PATH_MAPPER_VOCAB, PATH_CUMU_VOCAB_COUNTS)

# Load emptied databases
db_documents = CSVDatabase(PATH_DB_DOCUMENTS)
db_sents = CSVDatabase(PATH_DB_SENTENCES)
db_words = CSVDatabase(PATH_DB_WORDS)
mapper_vocab = JSONDatabase(PATH_MAPPER_VOCAB, wrapper=VocabularyMapper)
cumu_vocab_counts = JSONDatabase(PATH_CUMU_VOCAB_COUNTS, wrapper=VocabularyCounter)

# Load Document Frequency master file
with open(PATH_DOCUMENT_FREQ, 'rb') as infile:
    master_doc_freq = json.load(infile)


def create_pubmed_testset():
    dict_ = {
        "document_paths": data_file_paths,
        "db_documents": db_documents,
        "db_sents": db_sents,
        "db_words": db_words,
        "mapper_vocab": mapper_vocab,
        "cumu_vocab_counts": cumu_vocab_counts,
        "doc_freq": master_doc_freq
    }
    return dict_