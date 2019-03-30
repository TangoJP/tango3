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


if __name__ == '__main__':
    feed = feedparser.parse(BIORXIV_FEED_URL)
    entries = feed['entries']
    for e in entries[:5]:
        for k, v in e.items():
            print(k, v, '\n')

## Important keys
# id
# title
# link
# summary
# authors
# updated
# dc_identifier
# publisher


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
            doc_parser.metrics.date_updated = self.date_updated

            doc_parser.analyze()
            doc_parser.write2db(commit=True)
            
            scrape_session.session.commit()

        #***SESSION SHOULD BE CLOSED AT THE SCRAPER SESSION LEVEL AT THE END***
        




