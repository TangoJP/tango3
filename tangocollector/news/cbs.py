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


feedurl_world = 'https://www.cbsnews.com/latest/rss/world'
feedurl_usa = 'https://www.cbsnews.com/latest/rss/us'
feedurl_politics = 'https://www.cbsnews.com/latest/rss/politics'
feedurl_scitech = 'https://www.cbsnews.com/latest/rss/tech'
feedurl_health = 'https://www.cbsnews.com/latest/rss/health'
feedurl_entertainment = 'https://www.cbsnews.com/latest/rss/entertainment'
feedurl_money = 'https://www.cbsnews.com/latest/rss/moneywatch'

CBS_FEEDS = {
    "world": feedurl_world,
    "usa": feedurl_usa,
    "politics": feedurl_politics,
    "money": feedurl_money,
    "scitech": feedurl_scitech,
    "health": feedurl_health,
    "enterntainment": feedurl_entertainment
}


