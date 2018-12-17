import datetime as dt
import spacy
import re
import json
from collections import Counter
from abc import ABC, abstractmethod, abstractclassmethod
from levelup.scripts.orm_metrics import (
    WordMetricsORM, SentenceMetricsORM, DocumentMetricsORM)
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import CSVDatabase
from levelup.scripts.from_others import subject_object_extraction as soe

class AbstractORMParser(ABC):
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


class BaseORMParser(AbstractORMParser):
    """
    BaseORMParser that implements write2db() method required by
    AbstractORMParser. Any object that inherits from this class must have an
    attribute named 'metrics'
    """
    def write2db(self, session, commit=True):
        """
        Write to the database by using SQLAlchemy's session.add() method.
        """
        if self.is_new:
            session.add(self.metrics)
            if commit:
                session.commit()


class WordORMParser(BaseORMParser):
    """
    A class for parsing a Token object (from Spacy) into a postgresql via
    SQLAlchemy.
    """
    def __init__(self, token, mapper_vocab, session):
        """
        INPUTS:
        =======
        token : Token object from Spacy
        mapper_vocab : JSONDatabase(wrapper=VocabularyMapper)
        session : session object from SQLAlchemy

        ATTRIBUTES:
        ===========
        token : Token object
            Fromt the input
        lemmatized_token : str
            Lemmatized token via token.lemma_ attribute of Spacy obj
        mapper_vocab : JSONDatabase(wrapper=VocabularyMapper)
            Maps a (lemmatized) word to a word ID
        word_id : int
            Word ID mapped by mapper_vocab
        seesion : session created by sessionmaker() (SQLAlchemy)
            Session object used to conduct transactions
        is_new : boolean
            True if lemmatized_token exists in mapper_vocab (i.e. it's a newly
            encountered word)
        metrics: WordMetricsORM object
            ORM object to store token-related metrics / information.
        """
        lemma = token.lemma_
        self.token = token
        self.lemmatized_token = lemma if lemma != '-PRON-' else token.text.lower()
        self.mapper_vocab = mapper_vocab
        self.session = session

        # Check if lemmatized_token exists in the mapper_vocab 
        self.is_new = True if self.mapper_vocab.get(self.lemmatized_token) is None else False

        # Get the word_id. If it exists in the mapper, it gets the value,
        # if not, it creates a new key-value pair in the map
        self.word_id = self.mapper_vocab.get_word_id(self.lemmatized_token)

        # If new, create & initialize a new WordMetricsORM instance
        # If not new, retrive the existing obj with the word_id
        if self.is_new: 
            self.metrics = WordMetricsORM(word_id=self.word_id)
            self.metrics.initialize(self.token)
        else:           
            self.metrics = session.query(WordMetricsORM).filter_by(word_id=self.word_id).one()
            self.metrics.last_appearance = dt.datetime.now()

    # def register_and_count(self, vocab_counts):
    #     """
    #     Method that registers a token if it's a new one. Then, whether it's
    #     a new one or not, increments a cumulative counts for that token.

    #     vocab_counts : JSONDatabase(wrapper=VocabularyCounter)
    #         A JSON database for counting vocabulary. It does not have to be a
    #         master counter that holds the cumulative # of appearance.
    #     """
    #     # Update the vocab_counts
    #     vocab_counts.data.increment_or_insert(self.lemmatized_token, self.mapper_vocab.data)
        
    #     # Update the cumulative # of appearances for the word_id in WordMetricsORM
    #     self.metrics.num_appearance_cumulative = \
    #         vocab_counts.data[self.mapper_vocab.data[self.lemmatized_token]]

    
class SentenceORMParser(BaseORMParser):
    """
    A class for parsing a Sentence object (from Spacy) into a postgresql via
    SQLAlchemy. WordORMParser is nested in the for-loop of this parser.

    It takes in a 'sent' obj when spacy object is iterated via doc.sents, and
    iterates over tokens/words, which are processed by WordMetricsParser, as
    it also collects sentence level metrics.
    """
    def __init__(self, 
                 doc_id, 
                 in_doc_sentence_index,
                 sentence,
                 mapper_vocab,
                 session):
        """
        doc_id : int
            ID of the document the sentence is from
        in_doc_sentence_index : int
            The index of the sentence within the document. If it's the first
            sentence of the document, this would be 0. Then increments 
            subsequently.
        sentence : Spacy "sentence" from doc iterator
            Iterating 'sentence' yields Token objects.
        mapper_vocab : JSONDatabase(wrapper=VocabularyMapper)
            Maps a (lemmatized) word to a word ID
        seesion : session created by sessionmaker() (SQLAlchemy)
            Session object used to conduct transactions
        """
        # Attribute initialization and/or declarations
        self.sentence = sentence
        self.mapper_vocab = mapper_vocab
        self.metrics = SentenceMetricsORM(
            document_id=doc_id, 
            in_doc_sentence_index=in_doc_sentence_index)
        self.metrics.initialize(self.sentence)
        self.session = session

        self.is_new = True    # This implicitly assumes that every sentence is new. Attribute needed for write2db()

    def _check_words(self):
        """
        Tokenize the sentence, update the vocabulary as needed, and update the 
        words database with token metrics. It excludes registeration if the 
        token is_punct, is_space, or is_digit
        """
        for token in self.sentence:
            if (not token.is_punct) and (not token.is_space) and (not token.is_digit):
                
                # Instantiate a WordORMParser, which may contain new or existing word_is
                word_parser = WordORMParser(token, self.mapper_vocab, self.session)
                
                # Update the words database
                # If token.is_new, it creates a new object, otherwise updates
                # the database (word_parser.last_appearance instance would be updated)
                word_parser.write2db(self.session)

                # Update the vocabulary and cumulative counts
                # self.mapper_vocab.write()

                # Assign values to Sentence Metrics attributes
                self.metrics.word_ids.append(word_parser.word_id)
                self.metrics.pos_tags.append(word_parser.metrics.pos_tag)
                self.metrics.ent_types.append(word_parser.metrics.ent_type)

                self._check_relative_prns_and_advs(token)

                # self._check_tense(token)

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
        for chunk in self.sentence.noun_chunks:
            if remove_pattern1.match(chunk.text) is not None:
                continue
            elif bool(remove_pattern2.match(chunk.text)):
                if len(chunk.text.split()) <= 2:
                    continue
                else:
                    self.metrics.noun_chunks.append(remove_pattern2.sub('', chunk.text).strip())
            else:
                self.metrics.noun_chunks.append(chunk.text.replace('\n', ' ').strip())
                    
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
                .format(self.metrics.in_doc_sentence_index))
        self._check_words()
        self._check_noun_chunks()
        # self._check_pos_structure()
        self.metrics.num_words = len(self.metrics.word_ids)


class DocumentORMParser(BaseORMParser):
    """
    Highest level parser that WordORMParser and SentenceORMParser are nested
    in. It takes in a single document, iterates over its sentences via
    SentenceORMParses (and WordORMparsers that are nested in there), as it
    collects document level metrics.
    """
    def __init__(self, 
                 text, 
                 document_id, 
                 vocab_path,
                 session, model='en'):
        """
        INPUTS:
        =======
        text : str
            The document text to parse
        document_id : int
            ID of the document
        mapper_vocab : TBD
            Mapper for vocabulary. It maps a str (word) to an int (word_id)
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
        metrics : DocumentMetricsORM
            Object to collect document level metrics
        is_new : bool
            If document is new. By default it's always new.
        """
        self.nlp = spacy.load(model)
        self.text = text
        self.document_id = document_id

        self.vocab_path = vocab_path
        with open(self.vocab_path, 'rb') as infile:
            self.mapper_vocab = VocabularyMapper(json.load(infile))

        self.word_counter = Counter({})
        self.noun_chunks_counter = Counter({})
        self.pos_structure_counter = Counter({})
        self.relative_pronoun_counter = Counter({})
        self.tense_counter = Counter({})

        self.metrics = DocumentMetricsORM()
        self.metrics.initialize()

        self.is_new = True    # This implicitly assumes that every document is new. Attribute needed for write2csvdb()

        self.session = session
        self.session.add(self.metrics)

    def analyze(self):
        """
        Analyze the document by iterating over sentences.
        """
        print("Processing document #{:d} with Spacy...".format(self.document_id))

        # create nlp parsed document
        doc = self.nlp(self.text)

        # Iterate over sentences
        for sent_index, sent in enumerate(doc.sents):
            # Parse the sentence with SentenceORMParser
            sent_parser = SentenceORMParser(
                self.metrics.document_id,
                sent_index, 
                sent,
                self.mapper_vocab,
                self.session
            )
            sent_parser.analyze()
            sent_parser.write2db(self.session)

            # Add number attributes of metrics
            self.metrics.num_sentences += 1
            self.metrics.num_characters += sent_parser.metrics.num_characters
            self.metrics.num_words += sent_parser.metrics.num_words

            # Update Counter attributes
            self.word_counter += Counter(sent_parser.metrics.word_ids)
            self.noun_chunks_counter += Counter(sent_parser.metrics.noun_chunks)
            self.pos_structure_counter += Counter(sent_parser.metrics.pos_structure)
            self.relative_pronoun_counter += Counter(sent_parser.metrics.relative_pronouns)
            self.tense_counter += Counter(sent_parser.metrics.tense)

        # Re-assigne the metrics attributes with Counter objects
        self.metrics.word_counter = dict(self.word_counter)
        self.metrics.pos_structure_counter = dict(self.pos_structure_counter)
        self.metrics.relative_pronoun_counter = dict(self.relative_pronoun_counter)
        self.metrics.noun_chunks_counter = dict(self.noun_chunks_counter)
    
        # Save mapper_vocab
        self.mapper_vocab.write2json(self.vocab_path)


 ### END