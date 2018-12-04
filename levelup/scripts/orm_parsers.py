import numpy as np
import pandas as pd
import datetime as dt
import spacy
import json
from abc import ABC, abstractmethod, abstractclassmethod
# from levelup.scripts.basic_metrics import (
#     WordMetrics, SentenceMetrics, DocumentMetrics)
from levelup.scripts.orm_metrics import (
    WordMetricsORM, SentenceMetricsORM, DocumentMetricsORM
)
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import CSVDatabase


class AbstractORMParser(ABC):
    @abstractmethod
    def write2db(self, session):
        pass


class BaseORMParser(AbstractORMParser):
    def write2db(self, session, commit=True):
        if self.is_new:
            session.add(self.metrics)
            if commit:
                session.commit()


class WordORMParser(BaseORMParser):
    def __init__(self, token, mapper_vocab, session):
        """
        mapper_vocab : JSONDatabase(wrapper=VocabularyMapper)
        """
        lemma = token.lemma_
        self.token = token
        self.lemmatized_token = lemma if lemma != '-PRON-' else token.text.lower()
        self.mapper_vocab = mapper_vocab
        self.session = session

        self.is_new = True if self.mapper_vocab.data.get(self.lemmatized_token) is None else False
        self.word_id = self.mapper_vocab.data.get_word_id(self.lemmatized_token)

        if self.is_new:
            self.metrics = WordMetricsORM(word_id=self.word_id)
            self.metrics.initialize(self.token)
        else:
            self.metrics = session.query(WordMetricsORM).filter_by(word_id=self.word_id).one()
            self.metrics.last_appearance = dt.datetime.now()

    def register_and_count(self, vocab_counts):
        """
        vocab_counts : JSONDatabase(wrapper=VocabularyCounter)
        """
        vocab_counts.data.increment_or_insert(self.lemmatized_token, self.mapper_vocab.data)
        self.metrics.num_appearance_cumulative = \
            vocab_counts.data[self.mapper_vocab.data[self.lemmatized_token]]

    
class SentenceORMParser(BaseORMParser):

    def __init__(self, 
                 doc_id, 
                 in_doc_sentence_index,
                 sentence,
                 mapper_vocab,
                 cumu_vocab_counts, 
                 session):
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
        self.metrics = SentenceMetricsORM(
            document_id=doc_id, 
            in_doc_sentence_index=in_doc_sentence_index)
        self.metrics.initialize(self.sentence)
        self.session = session

        self.is_new = True    # This implicitly assumes that every sentence is new. Attribute needed for write2csvdb()

    def _check_words(self):
        """
        Tokenize the sentence, update the vocabulary as needed, and update the 
        words database.
        """
        for token in self.sentence:
            if (not token.is_punct) and (not token.is_space):
                word_parser = WordORMParser(token, self.mapper_vocab, self.session)
                
                # Update the cumu_vocab and words database
                word_parser.register_and_count(self.cumu_vocab_counts)
                word_parser.write2db(self.session)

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


class DocumentORMParser(BaseORMParser):

    def __init__(self, text, doc_id, 
                 mapper_vocab, cumu_vocab_counts,
                 session, model='en'):
        self.nlp = spacy.load(model)
        self.text = text
        self.doc_id = doc_id
        self.mapper_vocab = mapper_vocab
        self.cumu_vocab_counts = cumu_vocab_counts
        self.metrics = DocumentMetricsORM()
        self.session = session

        self.is_new = True    # This implicitly assumes that every document is new. Attribute needed for write2csvdb()

        self.session.add(self.metrics)

    def _check_sents(self):
        doc = self.nlp(self.text)
        for i, sent in enumerate(doc.sents):
            sent_parser = SentenceORMParser(
                self.metrics.document_id,
                i, 
                sent,
                self.mapper_vocab,
                self.cumu_vocab_counts,
                self.session
            )
            sent_parser.analyze()
            sent_parser.write2db(self.session)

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
