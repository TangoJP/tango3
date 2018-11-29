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
    
    def increment_or_insert(self, token, mapper_vocab):
        mapper_vocab.insert_if_new(token)
        _word_id = self.get(token)
        if _word_id is None:
            self[_word_id] = 1
        else:
            self[_word_id] = +1