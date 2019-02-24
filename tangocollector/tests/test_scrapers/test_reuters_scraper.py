import json
import unittest
import feedparser
import time
from tangocollector.news.reuters import ReutersSingleEntry, ReutersEntryManager
from tangocollector.scripts.session import InitializeDatabase, ScrapeSession
from tangocollector.scripts.vocabulary import VocabularyMapper

PATH_TESTDATA_ROOT = 'tangocollector/tests/test_data/'
PATH_MAPPER_VOCAB = PATH_TESTDATA_ROOT + 'mapper_vocab_reuters.json'
PATH_POSTGRES = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/tangocollector_test_reuters'
PATH_JSON = 'tangocollector/tests/test_data/test_init.json'
PATH_MANAGER_CACHE = 'tangocollector/tests/test_data/reuters_manager_cache.pickle'

class TestReutersSingleEntry(unittest.TestCase):

    def setUp(self):
        url = 'http://feeds.reuters.com/reuters/healthNews'
        feed = feedparser.parse(url)
        self.entries = feed['entries']

        init = InitializeDatabase('reuters_test', PATH_POSTGRES)
        init.initialize(PATH_JSON)

        self.session = init.session

    def test_parsing_and_mapping(self):
        t1 = time.time()

        for i, e in enumerate(self.entries[:5]):
            page = ReutersSingleEntry(e)
            page.parse_page()

            print("----------------------------------------------")
            print("Doc{} : {}".format(i+1, page.title))
            print("By {}".format(page.authors))
            print(page.text)
            print('\n')
            page.map2orm(i, self.session)
        
        t2 = time.time()

        # self.session.close()

        print("{} documents parsed and mapped to db in {}s".format(len(self.entries), t2-t1))


class TestReutersEntryManager(unittest.TestCase):

    def test_update_method(self):
        # Manager's queue and checked_list should be empty initially
        manager = ReutersEntryManager(PATH_MANAGER_CACHE)
        self.assertEqual(0, len(manager.queued))
        self.assertEqual(0, len(manager.checked_id))

        # Once it's updated, length of queue should be above zero (unless feed 
        # is actually empty, in which case this test will fail) and the
        # checked_list should be still empty
        manager.update()
        self.assertTrue(len(manager.queued) > 0)
        self.assertEqual(0, len(manager.checked_id))
    
    def test_mark_as_checked(self):
        num_check = 10                  # Number of entries to mark as checked

        # Manager instantiation and retrieve feed info by calling update()
        manager = ReutersEntryManager(PATH_MANAGER_CACHE)
        manager.update()

        # Mark num_check number of entries as checked
        queued_ids = list(manager.queued.keys())
        len_queue = len(manager.queued)
        if len_queue > num_check:       # if there's less feed than num_check, don't run
            for id_ in queued_ids[:num_check]:
                manager.mark_as_checked(id_)
            
            # Check result
            self.assertEqual(len_queue-num_check, len(manager.queued))
            self.assertEqual(num_check, len(manager.checked_id))

    def test_save_and_load(self):
        manager = ReutersEntryManager(PATH_MANAGER_CACHE)
        manager.update()
        manager.save_status()

        manager_copy = ReutersEntryManager(PATH_MANAGER_CACHE)
        manager_copy.load_status()

        self.assertEqual(manager.checked_id, manager_copy.checked_id)
        self.assertEqual(len(manager.queued), len(manager_copy.queued))
        self.assertEqual(
            sorted(list(manager.queued.keys())), 
            sorted(list(manager_copy.queued.keys()))
        )   # check if the IDs in the queue are the same
        

class TestReutersScrapeSession(unittest.TestCase):

    def setUp(self):
        init = InitializeDatabase('reuters_test', PATH_POSTGRES)
        init.initialize(PATH_JSON)
        init.close_all()

    def test_get_next_docment_id(self):
        manager = ReutersEntryManager(PATH_MANAGER_CACHE)
        manager.update()
        
        session = ScrapeSession(
            PATH_POSTGRES,
            manager
        )

        session._get_next_docment_id()
        print(session.next_id)

        session.close_all()

    def test_scrape(self):
        manager = ReutersEntryManager(PATH_MANAGER_CACHE)
        manager.update()

        session = ScrapeSession(
            PATH_POSTGRES,
            manager
        )

        session.scrape()
            

if __name__ == '__main__':
    unittest.main()