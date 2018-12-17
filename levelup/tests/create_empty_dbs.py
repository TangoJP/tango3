import pandas as pd
import spacy
import json
from levelup.scripts.vocabulary import VocabularyMapper

def create_empty_vocab(PATH_MAPPER_VOCAB):
    mapper_vocab = VocabularyMapper({})
    with open(PATH_MAPPER_VOCAB, 'w') as outfile:
            json.dump(mapper_vocab, outfile)
    mapper_vocab.write2json(PATH_MAPPER_VOCAB)


### END