#
# Classes for scraping articles on Reuters website
#

import feedparser
import requests
import pickle
import sqlalchemy
from bs4 import BeautifulSoup
from tangocollector.scripts.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from tangocollector.scripts.parsers import DocumentParser


feedurl_world = 'http://feeds.reuters.com/Reuters/worldNews'
feedurl_business = 'http://feeds.reuters.com/reuters/businessNews'
feedurl_health = 'http://feeds.reuters.com/reuters/healthNews'
feedurl_science = 'http://feeds.reuters.com/reuters/scienceNews'
feedurl_technology = 'http://feeds.reuters.com/reuters/technologyNews'
feedurl_entertainment = 'http://feeds.reuters.com/reuters/entertainment'
feedurl_company = 'http://feeds.reuters.com/reuters/companyNews'
feedurl_environment = 'http://feeds.reuters.com/reuters/environment'
feedurl_lifestyle = 'http://feeds.reuters.com/reuters/lifestyle'
feedurl_money = 'http://feeds.reuters.com/news/wealth'
feedurl_politics = 'http://feeds.reuters.com/Reuters/PoliticsNews'
feedurl_science = 'http://feeds.reuters.com/reuters/scienceNews'
feedurl_usa = 'http://feeds.reuters.com/Reuters/domesticNews'

Reuters_FEEDS = {
    "world": feedurl_world,
    "business": feedurl_business,
    "health": feedurl_health,
    "science": feedurl_science,
    "technology": feedurl_technology,
    "entertainment": feedurl_entertainment,
    "company": feedurl_company,
    "environment": feedurl_environment,
    "lifestyle": feedurl_lifestyle,
    "money": feedurl_money,
    "politics": feedurl_politics,
    "science": feedurl_science,
    "usa": feedurl_usa
}


class ReutersSingleEntry(AbstractSingleEntry):
    def __init__(self, entry, authors=[], categories=[]):
        super().__init__(entry)
        self.source = 'Reuters'
        self.categories = categories
        self.authors = authors
    
    def parse_page(self):
        page = requests.get(self.url)
        html = page.content
        
        if html is not None:
            soup = BeautifulSoup(html, 'lxml')

            try:
                title = soup.find(class_="ArticleHeader_headline")
                self.title = title.text
            except:
                self.title = "unknown"

            # try:
            #     author = soup.find(class_="Attribution_content")
            #     self.authors.append(author.text)
            # except:
            #     self.authors.append("unknown")

            try:
                body = soup.find(class_="StandardArticleBody_body")
                story = body.find_all("p")
                text = [p.text for p in story]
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
        

class ReutersEntryManager(AbstractEntryManager):
    """
    EntryManager for Reuters
    """
    def __init__(self, path_cache, feed=Reuters_FEEDS, max_cache=200):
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
            prev_manager = ReutersEntryManager(self.path_cache)
        self.feeds = prev_manager.feeds
        self.max_cache = prev_manager.max_cache
        self.checked_id = prev_manager.checked_id
        self.queued = prev_manager.queued

    def check_status(self):
        super().check_status(name='Reuters Entry Manager')

    def mark_as_checked(self, id_):
        super().mark_as_checked(id_)

    def _update_queue(self):
        """
        Accesses the Reuters RSS feed and adds new entries in the feed to the in_queue.
        """
        for category, feedurl in self.feeds.items():
            feed = feedparser.parse(feedurl)
            for entry in feed['entries']:
                if entry.id not in self.checked_id:
                    if entry.id in self.queued.keys():
                        self.queued[entry.id].categories.append(category)
                    else:
                        self.queued[entry.id] = ReutersSingleEntry(entry, categories=[category])

    def _update_checked(self):
        super()._update_checked()

    def update(self):
        super().update()
        





