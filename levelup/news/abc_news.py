#
# Classes for scraping articles on NBC website
#

import re
import feedparser
import requests
import pickle
import sqlalchemy
from bs4 import BeautifulSoup
from levelup.scripts.entry import (
    AbstractSingleEntry, AbstractEntryManager)
from levelup.scripts.parsers import DocumentParser
from selenium import webdriver
import time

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
        print("URL from BaseEntry:", self.url)
        
        time.sleep(1)
        browser = webdriver.Firefox()
        browser.get(self.url)
        html = browser.page_source
        browser.quit()

        # page = requests.get(
        #     self.url,
        #     headers={"User_Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/70.0.3538.77 Safari/537.36"})
        # html = page.content

        if html is not None:
            soup = BeautifulSoup(html, 'lxml')
            # print(soup.prettify())

            try:
                title = soup.find(class_=re.compile("StoryHeader"))#__mainHeadline--1gg9G fonts__tiemposHeadlineRegular--cwNOl"})
                self.title = title.text
            except:
                self.title = "unknown"

            try:
                author = soup.find("a", attrs={"class": re.compile("StoryPage__bylineAnchor")})
                self.authors.append(author.text)
            except:
                self.authors.append("unknown")

            try:
                body = soup.find(id=re.compile("articleBody"))
                story = body.find_all("p")

                text = [p.text for p in story]
                self.text = ' '.join(text)
            except:
                self.text = None
            # print("Checking Scraping: ", text)

            
            
            
            # except Exception as e:
            #     print(e)
            #     self.text = None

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