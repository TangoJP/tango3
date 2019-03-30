#
# Classes for scraping articles on BBC website
#

import feedparser
import pickle
import requests
from bs4 import BeautifulSoup
from tangocollector.scripts.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from tangocollector.scripts.parsers import DocumentParser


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
    "world": feedurl_world,
    "usa": feedurl_usa,
    "asia": feedurl_asia,
    "europe": feedurl_europe,
    "business": feedurl_business,
    "earnings": feedurl_earnings,
    "commentary": feedurl_commentary,
    "economy": feedurl_economy,
    "finance": feedurl_finance,
    "technology": feedurl_technology,
    "politics": feedurl_politics,
    "healthcare": feedurl_healthcare,
    "realestate": feedurl_realestate,
    "wealth": feedurl_wealth,
    "autos": feedurl_autos,
    "energy": feedurl_energy,
    "media": feedurl_media,
    "retail": feedurl_retail,
    "travel": feedurl_travel,
    "small_business": feedurl_smallbusiness,
    "investing": feedurl_investing,
    "personal_finance": feedurl_personalfinance
}


class CNBCSingleEntry(AbstractSingleEntry):
    def __init__(self, entry, categories=[]):
        super().__init__(entry)
        self.source = 'CNBC'
        self.categories = categories
        self.authors = []
    
    def parse_page(self):
        page = requests.get(self.url)
        html = page.content
        
        if html is not None:
            soup = BeautifulSoup(html, 'lxml')
            try:
                title = soup.find("h1", attrs={"class": "title", "itemprop": "name"})
                author = soup.find("a", attrs={"rel": "author"})
                body = soup.find("div", attrs={"class": "group", "itemprop": "articleBody"})
                story = body.find_all("p")

                text = [p.text for p in story\
                        if not p.text.startswith("WATCH: ")\
                        if p.text != 'Subscribe to CNBC on YouTube.']

                self.title = title.text
                self.authors.append(author.text)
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
                document_id,# if document_id is not None else self.id_, 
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


class CNBCEntryManager(AbstractEntryManager):
    def __init__(self, path_cache, feeds=CNBC_FEEDS, max_cache=200):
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
            prev_manager = CNBCEntryManager(self.path_cache)
        self.feeds = prev_manager.feeds
        self.max_cache = prev_manager.max_cache
        self.checked_id = prev_manager.checked_id
        self.queued = prev_manager.queued

    def check_status(self):
        super().check_status(name='CNBC Entry Manager')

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
                        self.queued[entry.id] = CNBCSingleEntry(entry, categories=[category])

    def _update_checked(self):
        super()._update_checked()

    def update(self):
        super().update()
    


