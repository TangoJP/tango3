import json
import unittest
import feedparser
import time
from levelup.scripts.scrapers.bbc import BBCSingleEntry
from levelup.scripts.scrapers.session import InitializeDatabase
from levelup.scripts.vocabulary import VocabularyMapper

PATH_TESTDATA_ROOT = 'levelup/tests/test_data/'
PATH_MAPPER_VOCAB = PATH_TESTDATA_ROOT + 'mapper_vocab_bbc.json'


class TestBBCSingleEntry(unittest.TestCase):

    def setUp(self):
        url1 = 'http://feeds.bbci.co.uk/news/world/rss.xml'
        url2 = 'http://feeds.bbci.co.uk/news/business/rss.xml'
        feed = feedparser.parse(url2)
        self.entries = feed['entries']

        # with open(PATH_MAPPER_VOCAB, 'rb') as infile:
        #     self.mapper_vocab = VocabularyMapper(json.load(infile))

        path_postgres = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_test_bbc'
        path_json = 'levelup/tests/test_data/test_init.json'

        init = InitializeDatabase('bbc_test', path_postgres)
        init.initialize(path_json)

        self.session = init.session

    def test_parsing_and_mapping(self):
        t1 = time.time()

        for i, e in enumerate(self.entries):
            page = BBCSingleEntry(e)
            page.parse_page()

            print("Doc{} : {}".format(i+1, page.title))

            page.map2orm(i, self.session, PATH_MAPPER_VOCAB)
        
        t2 = time.time()

        self.session.close()

        print("{} documents parsed and mapped to db in {}s".format(len(self.entries), t2-t1))

if __name__ == '__main__':
    unittest.main()