import pandas
import json
from levelup.scripts.custom_database import JSONDatabase

class VocabularyMapper(dict):

    def __init__(self, *args, **kwargs):
        self.store = dict()
        self.update(dict(*args, **kwargs))

    def insert_if_new(self, lemmatized_word):
        is_new  = self.get(lemmatized_word)
        if is_new is None:
            self[lemmatized_word] = len(self)

    def get_word_id(self, lemmatized_word):
        self.insert_if_new(lemmatized_word)
        return self[lemmatized_word]

    def write2json(self, json_path):
        """
        Save/write into a file/db as JSON
        """
        with open(json_path, 'w') as outfile:
            json.dump(self, outfile)


class VocabularyCounter(dict):
    def __init__(self, *args, **kwargs):
        self.store = dict()
        self.update(dict(*args, **kwargs))
    
    def increment_or_insert(self, lemmatized_word, mapper_vocab):
        """
        mapper_vocab : VocabularyMapper()
        """
        _word_id = mapper_vocab.get_word_id(lemmatized_word)
        if self.get(_word_id) is None:
            self[_word_id] = 1
        else:
            self[_word_id] += 1