import pandas

class VocabularyMapper(dict):

    def __init__(self, dict_):
        if type(dict_) == dict_:
            self = dict_
        else:
            raise TypeError(
                "VocabularyMapper can be initialized only with a dict object"
            )

    def insert_if_new(self, token):
        new_or_not  = self.get(token)
        if new_or_not is None:
            self[token] = len(self)

    def auto_update(self):
        """
        Automatically save/write into a file/db
        when updated
        """