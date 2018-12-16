import feedparser
import pandas as pd
import requests
from levelup.scripts.scrapers.abcs import AbstractSingleFeedEntry

feedurl_world = 'http://feeds.bbci.co.uk/news/world/rss.xml'
feedurl_business = 'http://feeds.bbci.co.uk/news/business/rss.xml'
feedurl_health = 'http://feeds.bbci.co.uk/news/health/rss.xml'
feedurl_science = 'http://feeds.bbci.co.uk/news/science_and_environment/rss.xml'
feedurl_technology = 'http://feeds.bbci.co.uk/news/technology/rss.xml'
feedurl_entertainment = 'http://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml'



class SingleFeedEntry(AbstractSingleFeedEntry):
    def __init__(self, entry):
        super().__init__(entry)
    
    def parse_entry_page(self):
        pass
