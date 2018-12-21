import os
import feedparser
import requests
import pickle
import sqlalchemy
import pandas as pd
from bs4 import BeautifulSoup
from levelup.scripts.scrapers.abcs import (
    AbstractSingleFeedEntry, AbstractEntryManager)
from levelup.scripts.scrapers.session import SQLAlchemySession
from levelup.scripts.orm.parsers import DocumentORMParser
from levelup.scripts.orm.metrics import DocumentMetricsORM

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


class BBCEntryManager(AbstractEntryManager):
    """
    Takes care of feeds. Creates a queue of entries to be scraped and also
    keeps tracks of entry IDs that have been checked. It's a data storage
    object and the addition to checked_id and removal from the queue should be
    done externally.
    """
    def __init__(self, path_cache, feed=BBC_FEEDS, max_cache=200):
        super().__init__(path_cache, feed, max_cache=200)

    def save_status(self):
        super().save_status()
        # """
        # For caching the status of the manager as a serialized pickle obj
        # """
        # with open(self.path_cache, 'wb') as outfile:
        #     pickle.dump(self, outfile)

    def load_status(self):
        """
        Load a cached status from a previous session.

        *** may want to replace the error handling with os.path
        """
        try:
            with open(self.path_cache, 'rb') as infile:
                prev_manager = pickle.load(infile)
        except:
            prev_manager = BBCEntryManager(self.path_cache)
        self.feeds = prev_manager.feeds
        self.max_cache = prev_manager.max_cache
        self.checked_id = prev_manager.checked_id
        self.queued = prev_manager.queued

    def mark_as_checked(self, id_):
        super().mark_as_checked(id_)
        # """
        # Remove an id_ and its associated entry obj from queued, then adds it
        # to checked list. If the operation fails, do nothing.
        # """
        # try:
        #     del self.queued[id_]
        #     self.checked_id.append(id_)
        # except:
        #     pass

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
        super()._update_checked()
        # """
        # Maintains the size of the checked_id list. By default, it keeps the
        # max_cache number of IDs in the checked_id list.
        # """
        # if len(self.checked_id) > self.max_cache:
        #     self.checked_id = self.checked_id[-self.max_cache:]

    def update(self):
        super().update()
        # """
        # Retrieves the feed to update the queue and manage the size of the checked-list.
        # """
        # self._update_queue()
        # self._update_checked()


# class BBCScrapeSession(SQLAlchemySession):
#     def __init__(self, 
#                  path_database, 
#                  path_mapper_vocab, 
#                  entry_manager,
#                  documents_table_name='documents'):
#         """
#         INPUTS:
#         =======
#         path_database : str
#             Path to the database the data are inserted into.
#         path_mapper_vocab : str
#             Path to the vocabulary mapper JSON file
#         entry_manager : BBCEnetryManager obj
#             BBCEntryManager obj
#         documents_table_name : str
#             Name of the table for documents in the database

#         ATTRIBUTES:
#         ===========
#         manager : BBCEntryManager
#             Manage feed entries to be scraped
#         """
#         # Initialize with SQLAlchemySession __init__()
#         super().__init__(path_database)

#         # Set paths for vocabulary mapper and entry_manager
#         self.path_mapper_vocab = path_mapper_vocab

#         # Load BBCEntryManager and update
#         print("Loading and updating BBCEntryManager...")
#         self.manager = entry_manager
#         self.manager.load_status()
#         self.manager.update()

#         # Name for documents
#         self.documents_table_name = documents_table_name

#     def _get_next_docment_id(self):
#         """
#         Access the documents table in the database and queries the document_id
#         of the last document inserted. Then adds 1 to it, so that next_id can
#         be used to inser the next document.
#         """
#         query = "SELECT MAX(document_id) as document_id FROM %s" % self.documents_table_name
#         try:
#             result = self.engine.execute(query).first()
#             self.next_id = result[0] + 1
#         except:
#             self.next_id = 1    # Needs to implement checker for whether the database was empty or the operation failed

#     def scrape(self):
#         """
#         Iterates over the queue in the entry manager. Each entry is scraped 
#         and the inserted into the documents table in the database. During the
#         insertion, DocumentsORMParser will parse the document and sends out
#         parsed data into words and sentences tables as well.

#         Note: It iterates over queued IDs instead of dictionary itself, because
#         the dictionary (manager.queue) is being updated as iteratoration proceeds.
#         """
#         # Assign self.next_id
#         self._get_next_docment_id()

#         # Scrape and map to DB using ORM
#         counter = 0
#         if self.next_id:
#             ids_queued = list(self.manager.queued.keys())
#             for i, id_ in enumerate(ids_queued):
#                 print("Processing {}...".format(id_))
#                 entry = self.manager.queued[id_]
#                 entry.parse_page()
#                 entry.map2orm(i + self.next_id, self.session, self.path_mapper_vocab)
#                 self.manager.mark_as_checked(id_)
#                 counter += 1
#         else:
#             raise AttributeError("\
#                 BBCScrapeSession._get_next_docment_id() returned None. \
#                 Check the name of the database and make sure 'document_id exists.'" )

#         print("{} entries scraped.".format(counter))

#         # Save the manager status and close the session
#         self.manager.save_status()
#         self.session.close_all()
#         print("...Session closed.")








