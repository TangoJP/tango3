import feedparser
import requests
import pandas as pd
from bs4 import BeautifulSoup
from levelup.scripts.scrapers.abcs import (
    AbstractScraper, AbstractSingleFeedEntry, AbstractEntryMapper)
from levelup.scripts.orm.parsers import DocumentORMParser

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
            body = soup.find("div", "story-body__inner") #soup.select(".story-body__inner")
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


class BBCEntryIterator:
    def __init__(self, feeds=BBC_FEEDS):
        self.feeds = feeds
        self.unique_ids = []

    def scrape_all(self, first_document_id, session, mapper_vocab):
        """
        *** In this implementation, category encountered first will be
        registered and subsequent appearances in other categories will be ignored.
        """
        for category, feedurl in self.feeds.items():
            feed = feedparser.parse(feedurl)
            entries = feed['entries']
            for entry in entries:
                if entry.id in self.unique_ids:
                    continue
                else:
                    self.unique_ids.append(entry.id)
                    e = BBCSingleEntry(entry, categories=[category])
                    e.parse_page()
                    e.map2orm(first_document_id, session, mapper_vocab)


class BBCScraper(AbstractScraper):
    def __init__(self):
        pass

    def scrape(self):
        super().scrape()


if __name__ == '__main__':
    feed = feedparser.parse(feedurl_science)
    entries = feed['entries']
    for e in entries[:1]:
        page = BBCSingleEntry(e)
        page.parse_page()
        print('='*10, page.title, '='*10)
        for k,v in e.items():
            print("{}: {}".format(k, v))
        # print(page.text)
        print('\n')