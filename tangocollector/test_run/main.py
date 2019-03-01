#
# Preliminary test run to collect data from BBC and CNBC
# Code is based on test_bbc_scraper.py
#
#

import os
import json
from tangocollector.news.bbc import BBCEntryManager
from tangocollector.news.cnbc import CNBCEntryManager
from tangocollector.news.abc_news import ABCEntryManager
from tangocollector.news.reuters import ReutersEntryManager
from tangocollector.scripts.session import InitializeDatabase, ScrapeSession


# NAME:ENTRY_MANAGER MAPPER
entry_manager_classes = {
    "BBC": BBCEntryManager#,
    # "CNBC": CNBCEntryManager,
    # "ABC": ABCEntryManager,
    # "Reuters": ReutersEntryManager
}

# Load config from a json file
with open('tangocollector/test_run/config.json', 'r') as infile:
    config = json.load(infile)

# Initialize as needed
init = InitializeDatabase('test_run', config['PATH_POSTGRES'])
if not os.path.isfile(config['PATH_INIT_JSON']):
    with open(config['PATH_INIT_JSON'], 'w') as f:
        f.write("{}")
init.initialize(config['PATH_INIT_JSON'])
init.close_all()

# Scrape by iterating over entry managers
managers = {
    key : value(config['PATHS_MANAGER_CACHE'][key])
    for key, value in entry_manager_classes.items()
}

for name, mngr in managers.items():
    print("{}: Updating EntryManager...".format(name))
    mngr.update()
    print("{}: {} entriess in the queue...".format(name, len(mngr.queued)))

    print("{}: Scraping...".format(name))
    session = ScrapeSession(
        config['PATH_POSTGRES'],
        mngr
    )
    session.scrape()

print("...Scraping complete.")