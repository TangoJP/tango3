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


class AbstractEntryManager(ABC):
    @abstractmethod
    def _update_queue(self):
        pass
    
    @abstractmethod
    def _update_checked(self):
        pass
    
    @abstractmethod
    def update(self):
        self._update_queue()
        self._update_checked()


class AbstractScraper(ABC):
    @abstractmethod
    def scrape(self):
        pass