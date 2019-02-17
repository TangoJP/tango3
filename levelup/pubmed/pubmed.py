#
# Classes for scraping Pubmed Info (Meta + Abstract)
#

import feedparser
import pickle
import requests
from bs4 import BeautifulSoup
from levelup.scripts.scrapers.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from levelup.scripts.orm.parsers import DocumentParser


class PubmedSingleEntry(AbstractSingleEntry):
    def __init__(self, entry, categories=[]):
        super().__init__(entry)
    
    def parse_page(self):
        pass
    
    def map2orm(self):
        pass


class PubmedEntryManager(AbstractEntryManager):
    def __init__(self):
        pass
    
    def save_status(self):
        super().save_status()
    
    def load_status(self):
        pass
    
    def check_status(self, name='EntryManager'):
        return super().check_status(name=name)
    
    def mark_as_checked(self, id_):
        super().mark_as_checked(id_)
    
    def _update_queue(self):
        pass
    
    def _update_checked(self):
        super()._update_checked()

    def update(self):
        super().update()

