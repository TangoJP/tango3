import pandas as pd
import json
from levelup.scripts.vocabulary import VocabularyMapper
from levelup.tests.create_empty_dbs import create_empty_vocab

PATH_TESTDATA_ROOT = 'levelup/tests/test_data/'
PATH_MAPPER_VOCAB = PATH_TESTDATA_ROOT + 'mapper_vocabulary.json'
DATA_DIR_ROOT = 'levelup/data/raw_data/test/pubmed_small/'

# create list of paths for document files
data_files = [
    'pmid17893233.txt', 'pmid20696938.txt', 'pmid23349462.txt',  
    'pmid28624666.txt', 'pmid19153223.txt', 'pmid23066834.txt',
    'pmid27697840.txt', 'pmid29374059.txt']
data_file_paths = [DATA_DIR_ROOT + path for path in data_files]

# Initialize / empty the test database files
create_empty_vocab(PATH_MAPPER_VOCAB)


with open(PATH_MAPPER_VOCAB, 'rb') as infile:
    json = json.load(infile)
    mapper_vocab = VocabularyMapper(json)


def create_pubmed_testset():
    dict_ = {
        "document_paths": data_file_paths,
        "mapper_vocab": mapper_vocab,
    }
    return dict_