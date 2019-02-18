#
# Classes for scraping articles on NBC website
#

import feedparser
import requests
import pickle
import sqlalchemy
from bs4 import BeautifulSoup
from levelup.scripts.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from levelup.scripts.parsers import DocumentParser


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
        page = requests.get(self.url)
        html = page.content
        
        if html is not None:
            soup = BeautifulSoup(html, 'lxml')
            try:
                title = soup.find("h1", attrs={"class": "StoryHeader__mainHeadline--1gg9G fonts__tiemposHeadlineRegular--cwNOl"})
                author = soup.find("a", attrs={"class": "StoryPage__bylineAnchor--11MiK"})
                body = soup.find("div", attrs={"id": "articleBody", "itemprop": "articleBody"})
                story = body.find_all("p")

                text = [p.text for p in story]

                self.title = title.text
                self.authors.append(author.text)
                self.text = ' '.join(text)

            except Exception as e:
                print(e)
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