from abc import ABC
from abc import abstractmethod



class AbstractSingleFeedEntry(ABC):
    def __init__(self, entry):
        self.id_ = entry.id
        self.link = entry.link
        self.title = entry.title
        self.date_published = entry.published
    
    @abstractmethod
    def parse_entry_page(self):
        pass