import numpy as np
import pandas as pd
import spacy
import json
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import CSVDatabase


class WordAnalyzer:
    def __init__(self, token, mapper_vocab):
        """
        mapper_vocab : JSONDatabase(wrapper=VocabularyMapper)
        """
        self.token = token
        self.lemmatized_token = token.lemma_
        self.mapper_vocab = mapper_vocab
        self.is_new = True if self.mapper_vocab.data.get(self.lemmatized_token) is None else False
        self._word_id = self.mapper_vocab.data.get_word_id(self.lemmatized_token)
        self._word_metrics = WordMetrics(self._word_id, self.token)

    def add_word_count(self, vocab_counts):
        """
        vocab_counts : JSONDatabase(wrapper=VocabularyCounter)
        """
        vocab_counts.data.increment_or_insert(self.lemmatized_token, self.mapper_vocab.data)
        self._word_metrics._num_appearance_cumulative = \
            vocab_counts.data[self.mapper_vocab.data[self.lemmatized_token]]

    def to_dict(self):
        dict_attrs = {
            "word_id": self._word_metrics._word_id,
            "lemmatized_word": self._word_metrics._lemmatized_word,
            "pos_tag": self._word_metrics._pos_tag,
            "num_appearance_cumulative": self._word_metrics._num_appearance_cumulative,
            "num_appearance_daily": self._word_metrics._num_appearance_daily,
            "num_appearance_weekly": self._word_metrics._num_appearance_weekly,
            "num_appearance_yearly": self._word_metrics._num_appearance_yearly,
            "difficulty": self._word_metrics.difficulty,
            "date_added": self._word_metrics._date_added
        }
        return dict_attrs

    def to_frame(self):
        df = pd.DataFrame([self.to_dict()])
        return df
        
    def write2csvdb(self, csvdb_words):
        """
        Write to CSVDatabase object
        """
        if self.is_new:
            csvdb_words.append(self.to_frame())
        csvdb_words.write(index=False)
    
    def write(self, db_words, overwrite=False):
        pass

    
class SentenceAnalyzer:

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
        self._sent_metrics = SentenceMetrics(
            doc_id, sent_id, in_doc_sentence_index, self.sentence)
        self._db_words = db_words

    def _check_words(self):
        """
        Tokenize the sentence, update the vocabulary as needed, and update the 
        words database.
        """
        for token in self.sentence:
            word_analyzer = WordAnalyzer(token, self.mapper_vocab)

            # Update the cumu_vocab and words database
            word_analyzer.add_word_count(self.cumu_vocab_counts)
            word_analyzer.write2csvdb(self._db_words)   # placeholder DB

            self.mapper_vocab.write()
            self.cumu_vocab_counts.write()

            # Assign values to Sentence Metrics attributes
            self._sent_metrics._word_ids.append(word_analyzer._word_id)
            self._sent_metrics._pos_tags.append(word_analyzer._word_metrics._pos_tag)

    def _check_pos_structure(self):
        pass

    def _find_relative_nouns(self):
        pass

    def _find_tense(self):
        pass
    
    def analyze(self):
        self._check_words()
        self._check_pos_structure()
        self._find_relative_nouns()
        self._find_tense()

    def to_dict(self):
        dict_attrs = {
            "sentence_id": self._sent_metrics._sentence_id,
            "document_id": self._sent_metrics._doc_id,
            "in_doc_sentence_index": self._sent_metrics._in_doc_sentence_index,
            "raw_text": self._sent_metrics.raw_text,
            "word_ids": self._sent_metrics._word_ids,
            "pos_tags": self._sent_metrics._pos_tags,
            "pos_structure": self._sent_metrics._pos_structure,
            "relative_pronouns": self._sent_metrics._relative_pronouns,
            "tense": self._sent_metrics._tense,
            "difficulty": self._sent_metrics._difficualty,
            "date_added": self._sent_metrics._date_added
        }
        return dict_attrs

    def to_frame(self):
        """
        db : Database in DataFrame format (for now)
        """
        df = pd.DataFrame([self.to_dict()])

        return df
    
    def write2csvdb(self, db_sentences):
        """
        Write to CSVDatabase object
        """
        db_sentences.append_and_write(self.to_frame(), index=False)

    def write(self, db_sentences):
        pass


class DocumentAnalyzer:

    def __init__(self, text, doc_id, 
                 mapper_vocab, cumu_vocab_counts,
                 db_words, db_sents, model='en'):
        self.nlp = spacy.load(model)
        self.text = text
        self._doc_id = doc_id
        self.mapper_vocab = mapper_vocab
        self.cumu_vocab_counts = cumu_vocab_counts
        self._doc_metrics = DocumentMetrics(self._doc_id)
        self._db_words = db_words
        self._db_sents = db_sents
        self.document_metrics = DocumentMetrics(doc_id)

    def _check_words(self):
        print("Processing document with Spacy...")
        doc = self.nlp(self.text)

        next_sent_id = len(self._db_sents)
        for i, sent in enumerate(doc.sents):
            sent_analyzer = SentenceAnalyzer(
                self._doc_id,
                next_sent_id + i,
                i, sent,
                self.mapper_vocab,
                self.cumu_vocab_counts,
                self._db_words
            )
            sent_analyzer.analyze()
            sent_analyzer.write2csvdb(self._db_sents)

            self._doc_metrics.num_sentences += 1
            self._doc_metrics.num_words += len(sent_analyzer._sent_metrics._word_ids)
    
    def _count_pos_structures(self):
        pass
    
    def _count_relative_pronouns(self):
        pass
    
    def _count_tenses(self):
        pass
    
    def analyze(self):
        self._check_words()
        self._count_pos_structures()
        self._count_relative_pronouns()
        self._count_tenses()

    
    def to_dict(self):
        dict_attrs = {
            "document_id": self._doc_metrics._doc_id,
            "num_characters": self._doc_metrics.num_characters,
            "num_words": self._doc_metrics.num_words,
            "num_sentences": self._doc_metrics.num_sentences,
            "pos_structure_counts": self._doc_metrics._pos_structure_counts,
            "relative_pronoun_counts": self._doc_metrics._relative_pronoun_counts,
            "tense_counts": self._doc_metrics._counts,
            "difficulty": self._doc_metrics.difficulty,
            "date_added": self._doc_metrics._date_added
        }
        return dict_attrs
    
    def to_frame(self):
        """
        db : Database in DataFrame format (for now)
        """
        df = pd.DataFrame([self.to_dict()])

        return df
    
    def write2csvdb(self, db_documents):
        """
        Write to CSVDatabase object
        """
        db_documents.append_and_write(self.to_frame(), index=False)