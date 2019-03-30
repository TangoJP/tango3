import unittest
import datetime as dt
from tangocollector.scripts.scrapers.session import InitializeDatabase, ScrapeSession
from tangocollector.scripts.orm.metrics import WordMetrics
from tangocollector.scripts.scrapers.bbc import BBCEntryManager
from tangocollector.scripts.vocabulary import VocabularyMapper

class TestInitializeDatabase(unittest.TestCase):

    def setUp(self):
        self.path_postgres = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/tangocollector_init'
        self.path_json = 'tangocollector/tests/test_data/test_init.json'

    def test_initialization(self):
        init = InitializeDatabase('test', self.path_postgres)

        self.assertEqual('test', init.name)
        assert(init.session)
        assert(init.connection)

        init.initialize(self.path_json)

        obj1 = WordMetrics(
            word_id=0,
            lemmatized_word="dragon",
            num_characters=6,
            pos_tag="NOUN",
            ent_type=None,
            # is_punct = False,
            # is_bracket = False,
            # is_quote = False,
            is_currency=False,
            prob=0.9,
            difficulty=0.5,
            date_added=dt.datetime.now(),
            last_appearance=dt.datetime.now()
        )

        init.session.add(obj1)
        init.session.commit()

        first_obj = init.session\
                        .query(WordMetrics)\
                        .filter_by(word_id=0).first()

        self.assertEqual(0, first_obj.word_id)
        self.assertEqual('dragon', first_obj.lemmatized_word)
        self.assertEqual('NOUN', first_obj.pos_tag)

        init.session.close()


class TestVocabularyCache(unittest.TestCase):
    
    def setUp(self):
        PATH_POSTGRES = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/tangocollector_test_run1'
        PATH_MANAGER_CACHE = 'tangocollector/test_run1/data/bbc_manager_cache.pickle'
    
        manager = BBCEntryManager(PATH_MANAGER_CACHE)
        manager.update()
        
        self.session = ScrapeSession(
            PATH_POSTGRES,
            manager
        )
        
    def test_vocabulary_cache_creation(self):
        # No mapper_vocab attribute before loading
        self.assertFalse(hasattr(self.session, 'mapper_vocab'))

        # Load vocabulary from postgres
        self.session._load_vocabulary_from_postgres(words_db="words")

        # Assert that mapper_vocab attribute exists
        self.assertTrue(hasattr(self.session, 'mapper_vocab'))
        self.assertTrue(isinstance(self.session.mapper_vocab, VocabularyMapper))

        print("============= Vocabulary Mapper =============")
        print(self.session.mapper_vocab)

        # Close the session
        self.session.close_all()

if __name__ == '__main__':
    unittest.main()