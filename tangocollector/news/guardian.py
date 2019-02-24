#
# Classes for scraping articles on NBC website
#

import feedparser
import requests
import pickle
import sqlalchemy
from bs4 import BeautifulSoup
from tangocollector.scripts.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from tangocollector.scripts.parsers import DocumentParser


