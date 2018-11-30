import pandas

class VocabularyMapper(dict):

    def __init__(self, *args, **kwargs):
        self.store = dict()
        self.update(dict(*args, **kwargs))

    def insert_if_new(self, lemmatized_word):
        new_or_not  = self.get(lemmatized_word)
        if new_or_not is None:
            self[lemmatized_word] = len(self)
        else:
            pass

    def get_word_id(self, lemmatized_word):
        self.insert_if_new(lemmatized_word)
        return self[lemmatized_word]

    def auto_update(self):
        """
        Automatically save/write into a file/db
        when updated
        """
        pass

class VocabularyCounter(dict):
    def __init__(self, *args, **kwargs):
        self.store = dict()
        self.update(dict(*args, **kwargs))
    
    def increment_or_insert(self, lemmatized_word, mapper_vocab):
        _word_id = mapper_vocab.get_word_id(lemmatized_word)
        if self.get(_word_id) is None:
            self[_word_id] = 1
        else:
            self[_word_id] += 1