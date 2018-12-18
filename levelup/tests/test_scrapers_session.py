import unittest
import datetime as dt
from levelup.scripts.scrapers.session import InitializeDatabase, ScrapeSession
from levelup.scripts.orm.metrics import WordMetricsORM

class TestInitializeDatabase(unittest.TestCase):

    def setUp(self):
        self.path_postgres = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_init'
        self.path_json = 'levelup/tests/test_data/test_init.json'

    def test_initialization(self):
        init = InitializeDatabase('test', self.path_postgres)

        self.assertEqual('test', init.name)
        assert(init.session)
        assert(init.connection)

        init.initialize(self.path_json)

        obj1 = WordMetricsORM(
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
                        .query(WordMetricsORM)\
                        .filter_by(word_id=0).first()

        self.assertEqual(0, first_obj.word_id)
        self.assertEqual('dragon', first_obj.lemmatized_word)
        self.assertEqual('NOUN', first_obj.pos_tag)

        init.session.close()


if __name__ == '__main__':
    unittest.main()