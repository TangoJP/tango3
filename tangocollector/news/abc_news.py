#
# Classes for scraping articles on NBC website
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
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

feedurl_world = 'http://feeds.abcnews.com/abcnews/internationalheadlines'
feedurl_usa = 'http://feeds.abcnews.com/abcnews/usheadlines'
feedurl_politics = 'http://feeds.abcnews.com/abcnews/politicsheadlines'
feedurl_money = 'http://feeds.abcnews.com/abcnews/moneyheadlines'   # This is business equivalent
feedurl_technology = 'http://feeds.abcnews.com/abcnews/technologyheadlines'
feedurl_health = 'http://feeds.abcnews.com/abcnews/healthheadlines'
feedurl_entertainment = 'http://feeds.abcnews.com/abcnews/entertainmentheadlines'
feedurl_sports = 'http://feeds.abcnews.com/abcnews/sportsheadlines'
feedurl_travel = 'http://feeds.abcnews.com/abcnews/travelheadlines'

ABC_FEEDS = {
    "world": feedurl_world,
    "usa": feedurl_usa,
    "politics": feedurl_politics,
    "money": feedurl_money,
    "technology": feedurl_technology,
    "health": feedurl_health,
    "enterntainment": feedurl_entertainment,
    "sports": feedurl_sports,
    "travel": feedurl_travel
}


class ABCSingleEntry(AbstractSingleEntry):
    def __init__(self, entry, categories=[]):
        super().__init__(entry)
        self.source = 'ABC'
        self.categories = categories
        self.authors = []
    
    def parse_page(self):        
        # time.sleep(1)
        if '/video/' not in self.url:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            browser = webdriver.Chrome(options=chrome_options)
            browser.get(self.url)
            html = browser.page_source
            browser.quit()

            if html is not None:
                soup = BeautifulSoup(html, 'lxml')

                try:
                    title = soup.find(class_=re.compile("StoryHeader"))
                    self.title = title.text
                except:
                    self.title = "unknown"

                try:
                    author = soup.find("a", attrs={"class": re.compile("StoryPage__bylineAnchor")})
                    self.authors.append(author.text)
                except:
                    self.authors.append("unknown")

                try:
                    body = soup.find(id=re.compile("articleBody"))
                    story = body.find_all("p")
                    text = [p.text for p in story]
                    self.text = ' '.join(text)
                except:
                    self.text = None

    def map2orm(self, document_id, scrape_session):
        """
        This is a copy of BBC version. It could be made generic
        """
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

        #***SESSION SHOULD BE CLOSED AFTER CALLING THIS***


class ABCEntryManager(AbstractEntryManager):
    """
    EntryManager for ABC news
    """
    def __init__(self, path_cache, feed=ABC_FEEDS, max_cache=200):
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
            prev_manager = ABCEntryManager(self.path_cache)
        self.feeds = prev_manager.feeds
        self.max_cache = prev_manager.max_cache
        self.checked_id = prev_manager.checked_id
        self.queued = prev_manager.queued

    def check_status(self):
        super().check_status(name='ABC Entry Manager')

    def mark_as_checked(self, id_):
        super().mark_as_checked(id_)

    def _update_queue(self):
        """
        Accesses the BBC RSS feed and adds new entries in the feed to the in_queue.
        """
        for category, feedurl in self.feeds.items():
            feed = feedparser.parse(feedurl)
            for entry in feed['entries']:
                if entry.id not in self.checked_id:
                    if entry.id in self.queued.keys():
                        self.queued[entry.id].categories.append(category)
                    else:
                        self.queued[entry.id] = ABCSingleEntry(entry, categories=[category])

    def _update_checked(self):
        super()._update_checked()

    def update(self):
        super().update()