#
# Preliminary test run to collect data from BioRxiv
# Code is based on main.py in /test_run
#
#

import os
import json
from tangocollector.biorxiv.biorxiv import BioRxivEntryManager
from tangocollector.scripts.session import InitializeDatabase, ScrapeSession


# Load config from a json file
with open('tangocollector/biorxiv/config.json', 'r') as infile:
    config = json.load(infile)

# Initialize as needed
init = InitializeDatabase('test_run', config['PATH_POSTGRES'])
if not os.path.isfile(config['PATH_INIT_JSON']):
    with open(config['PATH_INIT_JSON'], 'w') as f:
        f.write("{}")
init.initialize(config['PATH_INIT_JSON'])
init.close_all()

# Scrape by iterating over entry managers
mngr = BioRxivEntryManager(config['PATHS_MANAGER_CACHE'])
name = "BioRxiv"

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