import pandas

class VocabularyMapper(dict):

    def __init__(self, *args, **kwargs):
        self.store = dict()
        self.update(dict(*args, **kwargs))

    def insert_if_new(self, token):
        new_or_not  = self.get(token)
        if new_or_not is None:
            self[token] = len(self)
        else:
            pass

    def auto_update(self):
        """
        Automatically save/write into a file/db
        when updated
        """
        pass