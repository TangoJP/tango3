#
# Classes for scraping articles on CNN website
#

import re
import feedparser
import requests
import pickle
import sqlalchemy
from bs4 import BeautifulSoup
from tangocollector.scripts.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from tangocollector.scripts.parsers import DocumentParser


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


class CNNSingleEntry(AbstractSingleEntry):
    def __init__(self, entry, authors=[], categories=[]):
        super().__init__(entry)
        self.source = 'CNN'
        self.categories = categories
        self.authors = authors
    
    def parse_page(self):
        page = requests.get(self.url)
        html = page.content
        
        if html is not None:
            soup = BeautifulSoup(html, 'lxml')

            try:
                title = soup.find(class_="pg-headline")
                self.title = title.text
            except:
                self.title = "unknown"

            try:
                author = soup.find("a", attrs={"class": "metadata__byline__author"})
                self.authors.append(author.text)
            except:
                self.authors.append("unknown")

            try:
                body = soup.find("div", attrs={"class": "pg-rail-tall__body", "itemprop":"articleBody"})
                story = body.find_all(class_=re.compile("zn-body__paragraph"))
                text = [p_div.text for p_div in story]
                self.text = ' '.join(text)
            except:
                self.text = None

    def map2orm(self, document_id, scrape_session):
        if self.text is not None:
            doc_parser = DocumentParser(
                self.text, 
                document_id,
                scrape_session,
                model='en'
            )

            doc_parser.metrics.title = self.title
            doc_parser.metrics.source = self.source
            doc_parser.metrics.authors = self.authors
            doc_parser.metrics.categories = self.categories
            doc_parser.metrics.document_url = self.url

            doc_parser.analyze()
            doc_parser.write2db(commit=True)
            
            scrape_session.session.commit()

        #***SESSION SHOULD BE CLOSED AT THE SCRAPER SESSION LEVEL AT THE END***
        

class CNNEntryManager(AbstractEntryManager):
    """
    EntryManager for CNN
    """
    def __init__(self, path_cache, feed=CNN_FEEDS, max_cache=200):
        super().__init__(path_cache, feed, max_cache=200)

    def save_status(self):
        super().save_status()

    def load_status(self):
        """
        Load a cached status from a previous session.

        *** may want to replace the error handling with os.path
        """
        try:
            with open(self.path_cache, 'rb') as infile:
                prev_manager = pickle.load(infile)
        except:
            prev_manager = CNNEntryManager(self.path_cache)
        self.feeds = prev_manager.feeds
        self.max_cache = prev_manager.max_cache
        self.checked_id = prev_manager.checked_id
        self.queued = prev_manager.queued

    def check_status(self):
        super().check_status(name='CNN Entry Manager')

    def mark_as_checked(self, id_):
        super().mark_as_checked(id_)

    def _update_queue(self):
        """
        Accesses the CNN RSS feed and adds new entries in the feed to the in_queue.
        """
        for category, feedurl in self.feeds.items():
            feed = feedparser.parse(feedurl)
            for entry in feed['entries']:
                if entry.id not in self.checked_id:
                    if entry.id in self.queued.keys():
                        self.queued[entry.id].categories.append(category)
                    else:
                        self.queued[entry.id] = CNNSingleEntry(entry, categories=[category])

    def _update_checked(self):
        super()._update_checked()

    def update(self):
        super().update()
