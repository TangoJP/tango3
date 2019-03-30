#
# Abstract/base classes to be used for different sources. Some generic methods
# are already implemented in the abstract class, and others (the ones specific
# to each source) to be implemented in the child class.
#
#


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
        try:
            self.date_published = entry.published
        except:
            self.date_published = None
        self.text = ""

    @abstractmethod
    def parse_page(self):
        """
        Method for scraping the main text body from an HTML.
        """
        pass

    @abstractmethod
    def map2orm(self):
        """
        Method for mapping the scraped text via ORM
        """
        pass


class AbstractEntryManager(ABC):
    """
    Takes care of feeds. Creates a queue of entries to be scraped and also
    keeps tracks of entry IDs that have been checked. It's a data storage
    object and the addition to checked_id and removal from the queue should be
    done externally.
    """
    def __init__(self, path_cache, feeds, max_cache=200):
        """
        INPUTS/ATTRIBUTES:
        ==================
        path_cache : str path to a pickled file
            Path to the cahced status
        feeds : dict
            Collection of {category: url} for a particular feed source
        max_cache : int
            Number of checked_ids to remember
        queued : dict
            A key is an ID for a single entry (usually uses the one passef from
            feedparser) and the value is an AbstractSingleEntry obj. Check 
            implementstion of _update_queue() method in each child class.
        
        """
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
        """
        Method for loading the previously saved status (via pickle)
        """
        pass

    @abstractmethod
    def check_status(self, name='EntryManager'):
        print("========== {} Status ==========".format(name))
        print("Max # of Entries Cached: {}".format(self.max_cache))
        print("# Entries Currently Cached: {}".format(len(self.queued)))
        print("# Entries checked so far: {}".format(len(self.checked_id)))
        print("================================")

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
        """
        Method for updating the queue
        """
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
        """
        Update the stored data
        """
        self._update_queue()
        self._update_checked()
