import os
import feedparser
import requests
import pickle
import sqlalchemy
import pandas as pd
from bs4 import BeautifulSoup
from levelup.scripts.scrapers.abcs import (
    AbstractSingleEntry, AbstractEntryManager)
from levelup.scripts.scrapers.session import SQLAlchemySession
from levelup.scripts.orm.parsers import DocumentORMParser
from levelup.scripts.orm.metrics import DocumentMetricsORM

feedurl_world = 'http://feeds.bbci.co.uk/news/world/rss.xml'
feedurl_business = 'http://feeds.bbci.co.uk/news/business/rss.xml'
feedurl_health = 'http://feeds.bbci.co.uk/news/health/rss.xml'
feedurl_science = 'http://feeds.bbci.co.uk/news/science_and_environment/rss.xml'
feedurl_technology = 'http://feeds.bbci.co.uk/news/technology/rss.xml'
feedurl_entertainment = 'http://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml'

BBC_FEEDS = {
    "world": feedurl_world,
    "business": feedurl_business,
    "health": feedurl_health,
    "science": feedurl_science,
    "technology": feedurl_technology,
    "entertainment": feedurl_entertainment
}


class BBCSingleEntry(AbstractSingleEntry):
    def __init__(self, entry, authors=[], categories=[]):
        super().__init__(entry)
        self.source = 'BBC'
        self.categories = categories
        self.authors = authors
    
    def parse_page(self):
        page = requests.get(self.url)
        html = page.content
        
        if html is not None:
            soup = BeautifulSoup(html, 'lxml')
            body = soup.find("div", "story-body__inner")
            try:
                story = body.find_all("p")
                text = [p.text for p in story]
                self.text = ' '.join(text)
            except:
                self.text = None

    def map2orm(self, document_id, session, mapper_vocab):
        if self.text is not None:
            doc_parser = DocumentORMParser(
                self.text, 
                document_id if document_id is not None else self.id_, 
                mapper_vocab, 
                session,
                model='en'
            )

            doc_parser.metrics.title = self.title
            doc_parser.metrics.source = self.source
            doc_parser.metrics.authors = self.authors
            doc_parser.metrics.categories = self.categories
            doc_parser.metrics.document_url = self.url

            doc_parser.analyze()
            doc_parser.write2db(session)
            
            session.commit()

        #***SESSION SHOULD BE CLOSED AFTER CALLING THIS***
        
        # session.close()


class BBCEntryManager(AbstractEntryManager):
    """
    Takes care of feeds. Creates a queue of entries to be scraped and also
    keeps tracks of entry IDs that have been checked. It's a data storage
    object and the addition to checked_id and removal from the queue should be
    done externally.
    """
    def __init__(self, path_cache, feed=BBC_FEEDS, max_cache=200):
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
            prev_manager = BBCEntryManager(self.path_cache)
        self.feeds = prev_manager.feeds
        self.max_cache = prev_manager.max_cache
        self.checked_id = prev_manager.checked_id
        self.queued = prev_manager.queued

    def mark_as_checked(self, id_):
        super().mark_as_checked(id_)

    def _update_queue(self):
        """
        Accesses the RSS feed and adds new entries in the feed to the in_queue.
        """
        for category, feedurl in self.feeds.items():
            feed = feedparser.parse(feedurl)
            for entry in feed['entries']:
                if entry.id not in self.checked_id:
                    if entry.id in self.queued.keys():
                        self.queued[entry.id].categories.append(category)
                    else:
                        self.queued[entry.id] = BBCSingleEntry(entry, categories=[category])

    def _update_checked(self):
        super()._update_checked()

    def update(self):
        super().update()
        








