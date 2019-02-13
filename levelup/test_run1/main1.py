#
# Preliminary test run to collect data from BBC and CNBC
# Code is based on test_bbc_scraper.py
#
#

import os
import json
import unittest
import feedparser
import time
from levelup.scripts.scrapers.bbc import BBCSingleEntry, BBCEntryManager
from levelup.scripts.scrapers.cnbc import CNBCSingleEntry, CNBCEntryManager
from levelup.scripts.sessions.session import InitializeDatabase, ScrapeSession
from levelup.scripts.vocabulary import VocabularyMapper


PATH_ROOT = 'levelup/test_run1/'
PATH_MAPPER_VOCAB = PATH_ROOT + 'data/mapper_vocab.json'
PATH_POSTGRES = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_test_run1'
PATH_JSON = PATH_ROOT + 'data/init.json'
PATH_BBC_MANAGER_CACHE = PATH_ROOT + 'data/bbc_manager_cache.pickle'
PATH_CNBC_MANAGER_CACHE = PATH_ROOT + 'data/cnbc_manager_cache.pickle'

if True:
    init = InitializeDatabase('bbc_test', PATH_POSTGRES)
    if not os.path.isfile(PATH_JSON):
        with open(PATH_JSON, 'w') as f:
            f.write("{}")
    init.initialize(PATH_JSON)
    init.close_all()

managers = [
    BBCEntryManager(PATH_BBC_MANAGER_CACHE), 
    CNBCEntryManager(PATH_CNBC_MANAGER_CACHE)
]
names = ['BBC', 'CNBC']

# update manager
for i, mngr in enumerate(managers):
    print("{}: Updating EntryManager...".format(names[i]))
    mngr.update()
    print("{}: {} entriess in the queue...".format(names[i], len(mngr.queued)))

    print("{}: Scraping...".format(names[i]))
    session = ScrapeSession(
        PATH_POSTGRES,
        mngr
    )
    session.scrape()

print("...Scraping complete.")