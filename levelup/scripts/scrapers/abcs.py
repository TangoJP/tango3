from abc import ABC
from abc import abstractmethod



class AbstractSingleFeedEntry(ABC):
    def __init__(self, entry):
        self.id_ = entry.id
        self.url = entry.link
        self.title = entry.title
        self.date_published = entry.published
        self.text = ""

    @abstractmethod
    def parse_page(self):
        pass


class AbstractEntryMapper(ABC):
    def __init__(self, feed_entry):
        pass

    @abstractmethod
    def map_entry(self):
        pass

class AbstractScraper(ABC):
    @abstractmethod
    def scrape(self):
        pass