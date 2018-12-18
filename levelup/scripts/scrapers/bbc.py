import feedparser
import requests
import pickle
import pandas as pd
from bs4 import BeautifulSoup
from levelup.scripts.scrapers.abcs import (
    AbstractScraper, AbstractSingleFeedEntry, AbstractEntryManager)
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


class BBCScraper:
    def __init__(self, feed_entries, first_document_id):
        self.feed_entries = feed_entries

    def scrape(self, first_document_id, session, mapper_vocab):
        """
        *** In this implementation, category encountered first will be
        registered and subsequent appearances in other categories will be ignored.
        """
        for e in self.feed_entries:
            e.parse_page()
            e.map2orm(first_document_id, session, mapper_vocab)



if __name__ == '__main__':
    manager = BBCEntryManager()
    manager.update()
    
    print("checked: {}".format(len(manager.checked_id)))
    # print("queued: {}".format(manager.queued))
    queued_ids = list(manager.queued.keys())
    for id_ in queued_ids:
        manager.checked_id.append(id_)
        del manager.queued[id_]
        # print("{}({}): {}".format(v.title, v.categories, k))
    print("checked: {}".format(len(manager.checked_id)))
    print("queued: {}".format(manager.queued))

    # feed = feedparser.parse(feedurl_science)
    # entries = feed['entries']
    # for e in entries[:1]:
    #     page = BBCSingleEntry(e)
    #     page.parse_page()
    #     print('='*10, page.title, '='*10)
    #     for k,v in e.items():
    #         print("{}: {}".format(k, v))
    #     # print(page.text)
    #     print('\n')