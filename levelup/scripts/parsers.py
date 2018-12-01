import numpy as np
import pandas as pd
import spacy
import json
from abc import ABC, abstractmethod, abstractclassmethod
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import CSVDatabase


class AbstractParser(ABC):
    @abstractmethod
    def to_dict(self):
        pass
    
    @abstractmethod
    def to_frame(self):
        pass
    
    @abstractmethod
    def write2csvdb(self, csvdb):
        pass

    @abstractmethod
    def write(self, db):
        pass


class BaseParser(AbstractParser):
    def to_dict(self):
        return self.metrics.__dict__
    
    def to_frame(self):
        df = pd.DataFrame([self.to_dict()])
        return df
    
    def write2csvdb(self, csvdb):
        if self.is_new:
            csvdb.append(self.to_frame())
        csvdb.write(index=False)

    def write(self, db):
        pass


class WordParser(BaseParser):
    def __init__(self, token, mapper_vocab):
        """
        mapper_vocab : JSONDatabase(wrapper=VocabularyMapper)
        """
        # super().__init__()
        self.token = token
        self.lemmatized_token = token.lemma_
        self.mapper_vocab = mapper_vocab
        self.is_new = True if self.mapper_vocab.data.get(self.lemmatized_token) is None else False
        self.word_id = self.mapper_vocab.data.get_word_id(self.lemmatized_token)
        self.metrics = WordMetrics(self.word_id, self.token)

    def add_word_count(self, vocab_counts):
        """
        vocab_counts : JSONDatabase(wrapper=VocabularyCounter)
        """
        vocab_counts.data.increment_or_insert(self.lemmatized_token, self.mapper_vocab.data)
        self.metrics.num_appearance_cumulative = \
            vocab_counts.data[self.mapper_vocab.data[self.lemmatized_token]]

    
class SentenceParser(BaseParser):

    def __init__(self, 
                 doc_id, 
                 sent_id, 
                 in_doc_sentence_index,
                 sentence,
                 mapper_vocab,
                 cumu_vocab_counts, 
                 db_words):
        """
        sentence : Spacy "sentence" from doc iterator
        mapper_vocab : JSONDatabase(wrapper=VocabularyMapper)
        cumu_vocab_counts : JSONDatabase(wrapper=VocabularyCounter)
        db_words : CSVDatabase instance (for now)
        """
        # Attribute initialization and/or declarations
        self.sentence = sentence
        self.mapper_vocab = mapper_vocab
        self.cumu_vocab_counts = cumu_vocab_counts
        self.metrics = SentenceMetrics(
            doc_id, sent_id, in_doc_sentence_index, self.sentence)
        self.db_words = db_words

        self.is_new = True    # This implicitly assumes that every sentence is new. Attribute needed for write2csvdb()

    def _check_words(self):
        """
        Tokenize the sentence, update the vocabulary as needed, and update the 
        words database.
        """
        for token in self.sentence:
            word_parser = WordParser(token, self.mapper_vocab)
            
            # Update the cumu_vocab and words database
            word_parser.add_word_count(self.cumu_vocab_counts)
            word_parser.write2csvdb(self.db_words)   # placeholder DB

            # Update the vocabulary and cumulative counts
            self.mapper_vocab.write()
            self.cumu_vocab_counts.write()

            # Assign values to Sentence Metrics attributes
            self.metrics.word_ids.append(word_parser.word_id)
            self.metrics.pos_tags.append(word_parser.metrics.pos_tag)
            self.metrics.ent_types.append(word_parser.metrics.ent_type)

    def _check_pos_structure(self):
        pass

    def _find_relative_nouns(self):
        pass

    def _find_tense(self):
        pass
    
    def analyze(self):
        print("  Processing sentence #{:d} with Spacy..."\
                .format(self.metrics.in_doc_sentence_index))
        self._check_words()
        self._check_pos_structure()
        self._find_relative_nouns()
        self._find_tense()


class DocumentParser(BaseParser):

    def __init__(self, text, doc_id, 
                 mapper_vocab, cumu_vocab_counts,
                 db_words, db_sents, model='en'):
        self.nlp = spacy.load(model)
        self.text = text
        self.doc_id = doc_id
        self.mapper_vocab = mapper_vocab
        self.cumu_vocab_counts = cumu_vocab_counts
        self.metrics = DocumentMetrics(self.doc_id)
        self.db_words = db_words
        self.db_sents = db_sents
        self.document_metrics = DocumentMetrics(doc_id)

        self.is_new = True    # This implicitly assumes that every document is new. Attribute needed for write2csvdb()

    def _check_sents(self):
        doc = self.nlp(self.text)

        next_sent_id = len(self.db_sents)
        for i, sent in enumerate(doc.sents):
            sent_parser = SentenceParser(
                self.doc_id,
                next_sent_id + i,
                i, sent,
                self.mapper_vocab,
                self.cumu_vocab_counts,
                self.db_words
            )
            sent_parser.analyze()
            sent_parser.write2csvdb(self.db_sents)

            self.metrics.num_sentences += 1
            self.metrics.num_words += len(sent_parser.metrics.word_ids)
    
    def _count_pos_structures(self):
        pass
    
    def _count_relative_pronouns(self):
        pass
    
    def _count_tenses(self):
        pass
    
    def analyze(self):
        print("Processing document #{:d} with Spacy...".format(self.doc_id))
        self._check_sents()
        self._count_pos_structures()
        self._count_relative_pronouns()
        self._count_tenses()
