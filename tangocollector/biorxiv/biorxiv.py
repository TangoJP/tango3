#
# Scraper and entry manager for BioRxiv
#
#
#

import feedparser
import requests
import pickle
import sqlalchemy
from bs4 import BeautifulSoup
import pandas as pd
from tangocollector.scripts.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from tangocollector.scripts.parsers import DocumentParser

BIORXIV_FEED_URL = "http://connect.biorxiv.org/biorxiv_xml.php?subject=all"

class BioRxivSingleEntry(AbstractSingleEntry):
    def __init__(self, entry, authors=[], categories=[]):
        super().__init__(entry)
        self.source = entry['publisher']
        self.categories = categories
        self.authors = [a['name'] for a in entry['authors']]
        self.text = entry['summary']
        self.doi = entry['dc_identifier']
        self.date_updated = entry['updated']
    
    def parse_page(self):
        # Since parsing of information is already done at the feedparser
        # level, nothing happens here.
        pass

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
            doc_parser.metrics.doi = self.doi
            doc_parser.metrics.date_updated = self.date_updated

            doc_parser.analyze()
            doc_parser.write2db(commit=True)
            
            scrape_session.session.commit()

        #***SESSION SHOULD BE CLOSED AT THE SCRAPER SESSION LEVEL AT THE END***
        


class BioRxivEntryManager(AbstractEntryManager):
    def __init__(self, path_cache, feeds=BIORXIV_FEED_URL, max_cache=200):
        super().__init__(path_cache, feeds, max_cache=max_cache)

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
            prev_manager = BioRxivEntryManager(self.path_cache)
        self.feeds = prev_manager.feeds
        self.max_cache = prev_manager.max_cache
        self.checked_id = prev_manager.checked_id
        self.queued = prev_manager.queued

    def check_status(self):
        super().check_status(name='BioRxiv Entry Manager')

    def mark_as_checked(self, id_):
        super().mark_as_checked(id_)

    def _update_queue(self):
        """
        Accesses the RSS feed and adds new entries in the feed to the in_queue.
        """
        feed = feedparser.parse(self.feeds)
        for entry in feed['entries']:
            if entry.id not in self.checked_id:
                    self.queued[entry.id] = BioRxivSingleEntry(entry)

    def _update_checked(self):
        super()._update_checked()

    def update(self):
        super().update()

