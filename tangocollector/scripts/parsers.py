import re
import json
import spacy
import datetime as dt
from collections import Counter
from abc import ABC, abstractmethod, abstractclassmethod
from tangocollector.scripts.orms import (
    WordMetrics, SentenceMetrics, DocumentMetrics, NounChunkMetrics,
    WordAppearance, NounChunkAppearance)
from tangocollector.scripts.vocabulary import VocabularyMapper
from tangocollector.scripts.from_others import subject_object_extraction as soe


class AbstractParser(ABC):
    """
    Abstract class for Object Reltional Mapping parsers that utilize
    ORM via SQLAlchemy
    """
    @abstractmethod
    def write2db(self, session):
        """
        A require method for writing the attributes on to a database connected
        via 'session' input.
        """
        pass


class BaseParser(AbstractParser):
    """
    BaseParser that implements write2db() method required by
    AbstractParser. Any object that inherits from this class must have an
    attribute named 'metrics'
    """
    def write2db(self, commit=True):
        """
        Write to the database by using SQLAlchemy's session.add() method.
        """
        if self.is_new:
            self.scrape_session.session.add(self.metrics)
            if commit:
                self.scrape_session.session.commit()


class WordParser(BaseParser):
    """
    A class for parsing a Token object (from Spacy) into a postgresql via
    SQLAlchemy.
    """
    def __init__(self, token, scrape_session):
        """
        INPUTS:
        =======
        token : Token object from Spacy
        scrape_session : ScrapeSession object (see /scrapers/session.py)

        ATTRIBUTES:
        ===========
        token : Token object
            Fromt the input
        lemmatized_token : str
            Lemmatized token via token.lemma_ attribute of Spacy obj
        word_id : int
            Word ID mapped by session.mapper_vocab
        scrape_session : ScrapeSession object (see /scrapers/session.py)
            ScrapeSession object used to conduct transactions (via its 
            .session attribute) as well as to map vocabulary (via
            .mapper_vocab attribute)
        is_new : boolean
            True if lemmatized_token exists in session.mapper_vocab (i.e. it's a newly
            encountered word)
        metrics: WordMetrics object
            ORM object to store token-related metrics / information.
        """
        lemma = token.lemma_
        self.token = token
        self.lemmatized_token = lemma if lemma != '-PRON-' else token.text.lower()
        self.scrape_session = scrape_session

        # Check if lemmatized_token exists in the mapper_vocab 
        self.is_new = True if self.scrape_session.mapper_vocab.get(self.lemmatized_token) is None else False

        # Get the word_id. If it exists in the mapper, it gets the value,
        # if not, it creates a new key-value pair in the map
        self.word_id = self.scrape_session.mapper_vocab.get_word_id(self.lemmatized_token)

        # If new, create & initialize a new WordMetrics instance
        # If not new, retrive the existing obj with the word_id
        if self.is_new: 
            self.metrics = WordMetrics(word_id=self.word_id)
            self.metrics.initialize(self.token)
        else:
            try:           
                self.metrics = self.scrape_session.session.query(WordMetrics).filter_by(word_id=self.word_id).one()
                self.metrics.last_appearance = dt.datetime.now()
            except Exception as e:
                print("{}".format(e))
                print("word_id exists in vocabulary but not registered in words database.\
                      Creating a new entry with word_id={}.".format(self.word_id))
                self.metrics = WordMetrics(word_id=self.word_id)
                self.metrics.initialize(self.token)


class WordAppearanceParser(BaseParser):
    def __init__(self, word_id, sentence_id, scrape_session):
        self.word_id = word_id
        self.sentence_id = sentence_id
        self.scrape_session = scrape_session

        self.is_new = True
        self.metrics = WordAppearance()
        self.metrics.register(self.word_id, self.metrics.sentence_id)


class NounChunkParser(BaseParser):
    def __init__(self, noun_chunk, scrape_session):
        self.noun_chunk = noun_chunk
        self.scrape_session = scrape_session

        self.is_new = True if self.scrape_session.mapper_noun_chunks.get(self.noun_chunk) is None else False

        self.noun_chunk_id = self.scrape_session.mapper_noun_chunks.get_word_id(self.noun_chunk)

        if self.is_new:
            self.metrics = NounChunkMetrics(noun_chunk_id=self.noun_chunk_id)
            self.metrics.initialize(self.noun_chunk)
        else:
            try:
                self.metrics = self.scrape_session.session.query(NounChunkMetrics).filter_by(noun_chunk_id=self.noun_chunk_id).one()
                self.metrics.last_appearance = dt.datetime.now()
            except Exception as e:
                print("{}".format(e))
                print("noun_chunk_id exists in vocabulary but not registered in noun_chunks database.\
                      Creating a new entry with noun_chunk_id={}.".format(self.noun_chunk_id))
                self.metrics = NounChunkMetrics(noun_chunk_id=self.noun_chunk_id)
                self.metrics.initialize(self.noun_chunk)


class SentenceParser(BaseParser):
    """
    A class for parsing a Sentence object (from Spacy) into a postgresql via
    SQLAlchemy. WordParser is nested in the for-loop of this parser.

    It takes in a 'sent' obj when spacy object is iterated via doc.sents, and
    iterates over tokens/words, which are processed by WordMetricsParser, as
    it also collects sentence level metrics.
    """
    def __init__(self, 
                 doc_id, 
                 in_doc_index,
                 sentence,
                 scrape_session,
                 sentences_table_name='sentences'):
        """
        doc_id : int
            ID of the document the sentence is from
        in_doc_index : int
            The index of the sentence within the document. If it's the first
            sentence of the document, this would be 0. Then increments 
            subsequently.
        sentence : Spacy "sentence" from doc iterator
            Iterating 'sentence' yields Token objects.
        scrape_session : ScrapeSession object (see /scrapers/session.py)
            ScrapeSession object used to conduct transactions (via its 
            .session attribute) as well as to map vocabulary (via
            .mapper_vocab attribute)
        """
        # Attribute initialization and/or declarations
        self.sentence = sentence

        self.scrape_session = scrape_session

        # Get next sentence_id
        query = "SELECT MAX(sentence_id) as sentence_id FROM %s" % sentences_table_name
        try:
            result = self.scrape_session.engine.execute(query).first()
            next_id = result[0] + 1
        except:
            next_id = 1  

        self.metrics = SentenceMetrics(
            document_id=doc_id, 
            in_doc_index=in_doc_index)
        self.metrics.initialize(self.sentence)
        self.metrics.sentence_id = next_id

        self.is_new = True    # This implicitly assumes that every sentence is new. Attribute needed for write2db()

        self.word_appearances_list = []
        self.nchunk_appearances_list = []

    def _check_words(self):
        """
        Tokenize the sentence, update the vocabulary as needed, and update the 
        words database with token metrics. It excludes registeration if the 
        token is_punct, is_space, or is_digit
        """
        for token in self.sentence:
            if (not token.is_punct) and (not token.is_space) and (not token.is_digit):
                try:
                    # Instantiate a WordParser, which may contain new or existing word_is
                    word_parser = WordParser(token, self.scrape_session)
                    word_parser.metrics.num_appearance_cumulative += 1
                    word_parser.write2db(commit=True)

                    appearance = WordAppearance()
                    appearance.register(word_parser.word_id, self.metrics.sentence_id)
                    self.word_appearances_list.append(appearance)

                    # Assign values to Sentence Metrics attributes
                    self.metrics.word_ids.append(word_parser.word_id)
                    self.metrics.pos_tags.append(word_parser.metrics.pos_tag)
                    self.metrics.ent_types.append(word_parser.metrics.ent_type)

                    self._check_relative_prns_and_advs(token)

                except Exception as e: # If the operation fails, just continue for now.
                    print("word_id not inserted due to:{}".format(e))
                    continue

    def _check_noun_chunks(self):
        """Collect noun chunks in the sentence using Spacy API"""
        remove_pattern1 = re.compile(
            '^that |^this |^those |^these|^we$|^they$|^it$|^itself$|^them$|^others$', 
            re.IGNORECASE
        )
        remove_pattern2 = re.compile(
            '^the |^a |^an |^many |^no |^its |^their |^our |^numerous |^various |^other |^another |^recent |^i\.e\.,', 
            re.IGNORECASE
        )
        remove_list1 = [
            'i', 'you', 'he', 'she', 'they', 'we', 'it',
            'me', 'him', 'them', 'us',
            'my', 'your', 'his', 'her', 'their', 'its', '\'s',
            'mine', 'yours', 'hers', 'theirs',
            'myself', 'yourself', 'himself', 'herself', 
            'themselves', 'ourselves', 'itself', 'oneself',
            'who', 'when', 'what', 'where', 'which', 'that',
            'anyone', 'someone', '\'s'
        ]
        remove_list2 = [
            'Sunday', 'Monday', 'Tuesday', 'Wednesday', 
            'Thursday', 'Friday', 'Saturday',
            'January', 'February', 'March', 'April', #'May', 
            'June', 'July', 'August',
            'September', 'October', 'November', 'December',
            'Jan.', 'Feb.', 'Mar.', 'Apr.', 'Jun.', 'Jul.', 'Aug.',
            'Sep.', 'Oct.', 'Nov.', 'Dec.',
            'day', 'month', 'year'
        ]

        for chunk in self.sentence.noun_chunks:
            nchunk_text = None
            if remove_pattern1.match(chunk.text) is not None:
                continue
            elif bool(remove_pattern2.match(chunk.text)):
                if len(chunk.text.split()) <= 2:
                    continue
                else:
                    nchunk_text = remove_pattern2.sub('', chunk.text).strip()
            else:
                nchunk_text = chunk.text.replace('\n', ' ').strip()

                # Strip things like brackets
                nchunk_text = nchunk_text.strip("()\{\}[]<>/?!#$%*\"")
            
            # If all Uppercase, conver to title format
            if re.match(r'^([A-Z \':]+)$', nchunk_text, re.M):
                nchunk_text = nchunk_text.title()

            if (nchunk_text is not None) \
                and not (nchunk_text.lower() in remove_list1) \
                and not (nchunk_text in remove_list2):

                # Run parser
                nchunk_parser = NounChunkParser(nchunk_text, self.scrape_session)
                self.metrics.noun_chunk_ids.append(nchunk_parser.noun_chunk_id)
                nchunk_parser.metrics.num_appearance_cumulative += 1
                nchunk_parser.write2db(commit=True)

                # Register appearance in noun_chunk_appearance table
                appearance = NounChunkAppearance()
                appearance.register(nchunk_parser.noun_chunk_id, self.metrics.sentence_id)
                self.nchunk_appearances_list.append(appearance)

    def _check_pos_structure(self):
        """Identify gramatical structure of the sentence (e.g. SV, SVOO, etc)"""
        print(soe.findSVOs(self.sentence))

    def _check_relative_prns_and_advs(self, token):
        """Finds relative pronouns"""
        to_check = ['which', 'that', 'what', 'when', 'who', 'whom', 'why', 'how']
        if token.text.lower() in to_check:
            if (token.tag_ in ['WDT', 'WRB', 'WP', 'WP$']) \
            and (token.dep_ in ['dobj', 'pobj', 'nsubjpass', 'nsubj', 'advmod']):     #Picks up some which, what, and that
                self.metrics.relative_pronouns.append(token.text.lower())

    def _check_tense(self, token):
        # *** obviously it needs to get more sophisticated
        """Identifies the tense of the sentence"""
        map_tag_tense = {
            'VB': 'present',
            'VBD': 'past',
            'VBG': 'present_participle',    # may contain gerund
            'VBN': 'past_participle',
            'VBP': 'present',               # non-3rd pseron singular present
            'VBZ': 'present'
        }
        if token.pos_ == 'VERB':
            if token.tag_ in map_tag_tense.keys():
                self.metrics.tense.append(map_tag_tense[token.tag_])
                print("({}) {}"\
                .format(map_tag_tense[token.tag_], self.metrics.raw_text))

    def analyze(self):
        """
        Public API for runnng the sentence-level analysis.
        """
        print("  Processing sentence #{:d} with Spacy..."\
                .format(self.metrics.in_doc_index))
        self._check_words()
        self._check_noun_chunks()
        # self._check_pos_structure()
        self.metrics.num_words = len(self.metrics.word_ids)


class DocumentParser(BaseParser):
    """
    Highest level parser that WordParser and SentenceParser are nested
    in. It takes in a single document, iterates over its sentences via
    SentenceORMParses (and WordParsers that are nested in there), as it
    collects document level metrics.

    * document_id for DocumentORMMetrics is not specified explicitly here,
    however, the ORM seems to take care of that as it iterates over sentences.
    """
    def __init__(self, 
                 text,
                 document_id,
                 scrape_session, 
                 model='en',
                 sentences_table_name='sentences'):
        """
        INPUTS:
        =======
        text : str
            The document text to parse
        document_id : int
            ID of the document
        ###mapper_vocab : TBD
            Mapper for vocabulary. It maps a str (word) to an int (word_id)###
        session: SQLAlchemy session obj
        model : str
            Spacy model

        ATTRIBUTES (see INPUTS above for ones not listed below):
        ========================================================
        nlp : Spacy model
            Spacy model used to parse the text
        word_counter : Counter
            Counter object that collects word_id counts
        noun_chunks_counter : Counter
            Counter object that collects noum_chunks counts
        pos_structure_counter : Counter
            Counter object that collects pos_structure counts
        relative_pronoun_counter : Counter
            Counter object that collects rel. pronouns and adverbs counts
        tense_counter : Counter
            Counter object that collects tense counts
        metrics : DocumentMetrics
            Object to collect document level metrics
        is_new : bool
            If document is new. By default it's always new.
        """
        self.nlp = spacy.load(model)
        self.text = text
        self.document_id = document_id
        self.sentences_table_name = sentences_table_name

        self.word_counter = Counter({})
        self.noun_chunk_counter = Counter({})
        # self.pos_structure_counter = Counter({})
        self.relative_pronoun_counter = Counter({})
        self.tense_counter = Counter({})

        self.metrics = DocumentMetrics()
        self.metrics.initialize()
        self.metrics.document_id = document_id

        self.is_new = True    # This implicitly assumes that every document is new. Attribute needed for write2csvdb()

        self.scrape_session = scrape_session
        self.scrape_session.session.add(self.metrics)
        self.scrape_session.session.commit()

    def analyze(self):
        """
        Analyze the document by iterating over sentences.
        """
        print("Processing document #{:d} with Spacy...".format(self.metrics.document_id))

        # create nlp parsed document
        doc = self.nlp(self.text)

        # Iterate over sentences
        for sent_index, sent in enumerate(doc.sents):
            # Parse the sentence with SentenceParser
            sent_parser = SentenceParser(
                self.metrics.document_id,
                sent_index, 
                sent,
                self.scrape_session
            )
            # sent_parser.metrics.sentence_id = self.next_id + sent_index
            sent_parser.analyze()
            sent_parser.write2db(commit=True)

            self.scrape_session.session.add_all(sent_parser.word_appearances_list)
            self.scrape_session.session.add_all(sent_parser.nchunk_appearances_list)

            # Add number attributes of metrics
            self.metrics.num_sentences += 1
            self.metrics.num_characters += sent_parser.metrics.num_characters
            self.metrics.num_words += sent_parser.metrics.num_words

            # Update Counter attributes
            self.word_counter += Counter(sent_parser.metrics.word_ids)
            self.noun_chunk_counter += Counter(sent_parser.metrics.noun_chunk_ids)
            # self.pos_structure_counter += Counter(sent_parser.metrics.pos_structure)
            self.relative_pronoun_counter += Counter(sent_parser.metrics.relative_pronouns)
            self.tense_counter += Counter(sent_parser.metrics.tense)

        # Re-assigne the metrics attributes with Counter objects
        self.metrics.word_counter = dict(self.word_counter)
        # self.metrics.pos_structure_counter = dict(self.pos_structure_counter)
        self.metrics.relative_pronoun_counter = dict(self.relative_pronoun_counter)
        self.metrics.noun_chunk_counter = dict(self.noun_chunk_counter)
    


 ### END