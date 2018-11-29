import unittest
from levelup.scripts.vocabulary_mapper import VocabularyMapper

class TestVocabularyMapper(unittest.TestCase):

    def setUp(self):
        self.dict_ = {
            "apple": 0,
            "orange": 1,
            "banana": 2
        }
        self.vocab_mapper = VocabularyMapper(self.dict_)
    
    def test_insert_if_new_existing(self):
        existing_token = "apple"
        self.vocab_mapper.insert_if_new(existing_token)
        self.assertDictEqual(self.vocab_mapper, 
            {"apple": 0, "orange": 1, "banana": 2})
        print(self.vocab_mapper)

    def test_insert_if_new_new(self):
        existing_token = "apple"
        new_token1 = "kiwi"
        new_token2 = "cider"

        self.vocab_mapper.insert_if_new(new_token1)
        self.assertDictEqual(self.vocab_mapper, 
            {"apple": 0, "orange": 1, "banana": 2, "kiwi": 3})
        print(self.vocab_mapper)

        self.vocab_mapper.insert_if_new(existing_token)
        self.assertDictEqual(self.vocab_mapper, 
            {"apple": 0, "orange": 1, "banana": 2, "kiwi": 3})
        print(self.vocab_mapper)

        self.vocab_mapper.insert_if_new(new_token2)
        self.assertDictEqual(self.vocab_mapper, 
            {"apple": 0, "orange": 1, "banana": 2, "kiwi": 3, "cider": 4})
        print(self.vocab_mapper)

if __name__ == "__main__":
    unittest.main()
