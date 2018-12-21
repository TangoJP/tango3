import feedparser
import pandas as pd
from levelup.scripts.scrapers.abcs import (
    AbstractSingleEntry, AbstractEntryManager)

feedurl_world = 'https://www.cnbc.com/id/100727362/device/rss/rss.html'
feedurl_usa = 'https://www.cnbc.com/id/15837362/device/rss/rss.html'
feedurl_asia = 'https://www.cnbc.com/id/19832390/device/rss/rss.html'
feedurl_europe = 'https://www.cnbc.com/id/19794221/device/rss/rss.html'
feedurl_business = 'https://www.cnbc.com/id/10001147/device/rss/rss.html'
feedurl_earnings = 'https://www.cnbc.com/id/15839135/device/rss/rss.html'
feedurl_commentary = 'https://www.cnbc.com/id/100370673/device/rss/rss.html'
feedurl_economy = 'https://www.cnbc.com/id/20910258/device/rss/rss.html'
feedurl_finance = 'https://www.cnbc.com/id/10000664/device/rss/rss.html'
feedurl_technology = 'https://www.cnbc.com/id/19854910/device/rss/rss.html'
feedurl_politics = 'https://www.cnbc.com/id/10000113/device/rss/rss.html'
feedurl_healthcare = 'https://www.cnbc.com/id/10000108/device/rss/rss.html'
feedurl_realestate = 'https://www.cnbc.com/id/10000115/device/rss/rss.html'
feedurl_wealth = 'https://www.cnbc.com/id/10001054/device/rss/rss.html'
feedurl_autos = 'https://www.cnbc.com/id/10000101/device/rss/rss.html'
feedurl_energy = 'https://www.cnbc.com/id/19836768/device/rss/rss.html'
feedurl_media = 'https://www.cnbc.com/id/10000110/device/rss/rss.html'
feedurl_retail = 'https://www.cnbc.com/id/10000116/device/rss/rss.html'
feedurl_travel = 'https://www.cnbc.com/id/10000739/device/rss/rss.html'
feedurl_smallbusiness = 'https://www.cnbc.com/id/44877279/device/rss/rss.html'
feedurl_investing = 'https://www.cnbc.com/id/15839069/device/rss/rss.html'
feedurl_personalfinance = 'https://www.cnbc.com/id/21324812/device/rss/rss.html'

CNBC_FEEDS = {

}



class CNBCSingleEntry(AbstractSingleEntry):
    def __init__(self, entry, authors=[], categories=[]):
        super().__init__(entry)
        self.source = 'BBC'
        self.categories = categories
        self.authors = authors
    
    def parse_page(self):
        super().parse_page()
    
    def map2orm(self):
        super().map2orm()


class CNBCEntryManager(AbstractEntryManager):
    def __init__(self, path_cache, feeds=CNBC_FEEDS, max_cache=200):
        super().__init__(path_cache, feeds, max_cache=max_cache)

    def save_status(self):
        super().save_status()

    def load_status(self):
        super().load_status()

    def mark_as_checked(self, id_):
        super().mark_as_checked(id_)

    def _update_queue(self):
        super()._update_queue()

    def _update_checked(self):
        super()._update_checked()

    def update(self):
        super().update()



