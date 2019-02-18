#
# Classes for scraping articles on NBC website
#

import feedparser
import requests
import pickle
import sqlalchemy
from bs4 import BeautifulSoup
from levelup.scripts.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from levelup.scripts.parsers import DocumentParser


feedurl_world = 'http://rss.cnn.com/rss/edition_world.rss'
feedurl_africa = 'http://rss.cnn.com/rss/edition_africa.rss'
feedurl_americas = 'http://rss.cnn.com/rss/edition_americas.rss'
feedurl_asia = 'http://rss.cnn.com/rss/edition_asia.rss'
feedurl_europe = 'http://rss.cnn.com/rss/edition_europe.rss'
feedurl_middleeast = 'http://rss.cnn.com/rss/edition_meast.rss'
feedurl_usa = 'http://rss.cnn.com/rss/edition_us.rss'
feedurl_money = 'http://rss.cnn.com/rss/money_news_international.rss'
feedurl_technology = 'http://rss.cnn.com/rss/edition_technology.rss'
feedurl_science = 'http://rss.cnn.com/rss/edition_space.rss'
feedurl_entertainment = 'http://rss.cnn.com/rss/edition_entertainment.rss'
feedurl_sports = 'http://rss.cnn.com/rss/edition_sport.rss'
feedurl_travel = 'http://rss.cnn.com/rss/edition_travel.rss'

CNN_FEEDS = {
    "world": feedurl_world,
    "africa": feedurl_africa,
    "americas": feedurl_americas,
    "asia": feedurl_asia,
    "europe": feedurl_europe,
    "middleeast": feedurl_middleeast,
    "usa": feedurl_usa,
    "money": feedurl_money,
    "technology": feedurl_technology,
    "science": feedurl_science,
    "enterntainment": feedurl_entertainment,
    "sports": feedurl_sports,
    "travel": feedurl_travel
}



