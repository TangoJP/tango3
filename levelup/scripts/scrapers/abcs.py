from abc import ABC
from abc import abstractmethod
import pickle


class AbstractSingleEntry(ABC):
    """
    Abstract class for SingleEntry classes. The inherited class would receive
    a single entry from an EntryManager object. parse_page() method would 
    access the page link/url, and parses the HTML to extract the main text.
    map2orm() would process the parsed text and map it to the database via
    ORMParsers.
    """
    def __init__(self, entry):
        self.id_ = entry.id
        self.url = entry.link
        self.title = entry.title
        self.date_published = entry.published
        self.text = ""

    @abstractmethod
    def parse_page(self):
        pass

    @abstractmethod
    def map2orm(self):
        pass


class AbstractEntryManager(ABC):
    def __init__(self, path_cache, feeds, max_cache=200):
        self.path_cache = path_cache
        self.feeds = feeds
        self.max_cache = max_cache
        self.checked_id = []
        self.queued = {}

    @abstractmethod
    def save_status(self):
        """
        For caching the status of the manager as a serialized pickle obj
        """
        with open(self.path_cache, 'wb') as outfile:
            pickle.dump(self, outfile)

    @abstractmethod
    def load_status(self):
        pass

    @abstractmethod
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

    @abstractmethod
    def _update_queue(self):
        pass
    
    @abstractmethod
    def _update_checked(self):
        """
        Maintains the size of the checked_id list. By default, it keeps the
        max_cache number of IDs in the checked_id list.
        """
        if len(self.checked_id) > self.max_cache:
            self.checked_id = self.checked_id[-self.max_cache:]
    
    @abstractmethod
    def update(self):
        self._update_queue()
        self._update_checked()


# class AbstractScraper(ABC):
#     @abstractmethod
#     def scrape(self):
#         pass


    
