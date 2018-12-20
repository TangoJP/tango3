import feedparser
import requests
import pickle
import sqlalchemy
import pandas as pd
from bs4 import BeautifulSoup
from levelup.scripts.scrapers.abcs import (
    AbstractScraper, AbstractSingleFeedEntry, AbstractEntryManager)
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


class BBCSingleEntry(AbstractSingleFeedEntry):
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


class BBCEntryManager:
    """
    Takes care of feeds. Creates a queue of entries to be scraped and also
    keeps tracks of entry IDs that have been checked. It's a data storage
    object and the addition to checked_id and removal from the queue should be
    done externally.
    """
    def __init__(self, feeds=BBC_FEEDS, max_cache=200):
        self.feeds = feeds
        self.max_cache = max_cache
        self.checked_id = []
        self.queued = {}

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
        """
        Maintains the size of the checked_id list. By default, it keeps the
        max_cache number of IDs in the checked_id list.
        """
        if len(self.checked_id) > self.max_cache:
            self.checked_id = self.checked_id[:-self.max_cache]

    def save_status(self, path):
        """
        For caching the status of the manager as a serialized pickle obj
        """
        with open(path, 'wb') as outfile:
            pickle.dump(self, outfile)

    def load_status(self, path):
        """
        Load a cached status from a previous session.
        """
        with open(path, 'rb') as infile:
            prev_manager = pickle.load(infile)
        self.feeds = prev_manager.feeds
        self.max_cache = prev_manager.max_cache
        self.checked_id = prev_manager.checked_id
        self.queued = prev_manager.queued

    def mark_as_checked(self, id_):
        """
        Remove an id_ and its associated entry obj from queued, then adds it
        to checked list. If the operation fails, do nothing.
        """
        try:
            del self.queued[id_]
            self.checked_id.append(id_)
        except:
            pass

    def update(self):
        """
        Retrieves the feed to update the queue and manage the size of the checked-list.
        """
        self._update_queue()
        self._update_checked()


class BBCScrapeSession(SQLAlchemySession):
    def __init__(self, path_database, path_vocab_path, 
                 entry_manager, document_db_name='documents'):
        super().__init__(path_database)
        self.path_vocab_path = path_vocab_path
        self.manager = entry_manager
        self.document_db_name = document_db_name

    def _get_next_docment_id(self):
        query = "SELECT MAX(document_id) as document_id FROM %s" % self.document_db_name
        try:
            result = self.engine.execute(query).first()
            self.next_id = result[0] + 1
        except:
            self.next_id = None

    def scrape(self):
        """
        *** When calling this object, make sure the manager is loaded, updated
        before being input to this obj, and the saved after the session ends.

        *** It iterates over queued IDs instead of dictionary itself, because
        the dictionary is being updated as iteratoration proceeds.
        """
        # Assign self.next_id
        self._get_next_docment_id()

        # Scrape and map to DB using ORM
        if self.next_id:
            ids_queued = list(self.manager.queued.keys())
            for i, id_ in enumerate(ids_queued):
                entry = self.manager.queued[id_]
                entry.parse_page()
                entry.map2orm(i + self.next_id, self.session, self.path_vocab_path)
                self.manager.mark_as_checked(id_)
        else:
            raise AttributeError("\
                BBCScrapeSession._get_next_docment_id() returned None. \
                Check the name of the database and make sure \'document_id exists.\'" )

        self.session.close_all()








