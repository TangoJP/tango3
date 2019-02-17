#
# Classes for scraping articles on NBC website
#

import feedparser
import requests
import pickle
import sqlalchemy
from bs4 import BeautifulSoup
from levelup.scripts.scrapers.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from levelup.scripts.orm.parsers import DocumentParser

