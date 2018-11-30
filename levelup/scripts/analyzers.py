import numpy as np
import pandas as pd
import spacy
import json
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper
)


class WordAnalyzer:
    def __init__(self, token, mapper_vocab):
        self.token = token
        self.lemmatized_token = token.lemma_
        self.mapper_vocab = mapper_vocab
        self.is_new = False if self.mapper_vocab.get(self.lemmatized_token) else True
        self._word_id = self.mapper_vocab.get_word_id(self.lemmatized_token)
        self._word_metrics = WordMetrics(self._word_id, self.token)

    def add_word_count(self, vocab_counts):
        vocab_counts.increment_or_insert(self.lemmatized_token, self.mapper_vocab)
        self._word_metrics._num_appearance_cumulative = \
            vocab_counts[self.mapper_vocab[self.lemmatized_token]]

    def to_dict(self):
        dict_attrs = {
            "word_id": self._word_metrics._word_id,
            "lemmatized_word": self._word_metrics._lemmatized_word,
            "pos_tag": self._word_metrics._pos_tag,
            "date_added": self._word_metrics._date_added,
            "num_appearance_cumulative": self._word_metrics._num_appearance_cumulative,
            "num_appearance_daily": self._word_metrics._num_appearance_daily,
            "num_appearance_weekly": self._word_metrics._num_appearance_weekly,
            "num_appearance_yearly": self._word_metrics._num_appearance_yearly,
            "difficulty": self._word_metrics.difficulty
        }
        return dict_attrs

    def to_frame(self):
        df = pd.DataFrame([self.to_dict()])
        return df
        
    def write2DF(self, db_words):
        # if type(db_words) == str:
        #     db = pd.read_csv(db_words)
        # elif isinstance(db_words, pd.DataFrame):
        #     db = db_words
        # else:
        #     raise TypeError("db_words must be a path (str) or DataFrame")
        db_words = db_words.append(self.to_frame())
        return db_words

    def write2csv(self, db_words, path):
        self.write2DF(db_words)
        db_words.to_csv(path, index=False)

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
        for i, token in enumerate(self.sentence):
            word_analyzer = WordAnalyzer(token, self.mapper_vocab)
            word_analyzer.add_word_count(self.cumu_vocab_counts)
            self._sent_metrics._word_ids.append(word_analyzer._word_id)
            self._sent_metrics._pos_tags.append(word_analyzer._word_metrics._pos_tag)
            self._db_words = word_analyzer.write2DF(self._db_words)       # placeholder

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
            "difficulty": self._sent_metrics._difficualty
        }
        return dict_attrs

    def to_frame(self):
        """
        db : Database in DataFrame format (for now)
        """
        df = pd.DataFrame([self.to_dict()])

        return df
    
    def write2csv(self, db_sentences, path):
        if type(db_sentences) == str:
            db = pd.read_csv(db_sentences)
        elif isinstance(db_sentences, pd.DataFrame):
            db = db_sentences
        else:
            raise TypeError("db_words must be a path (str) or DataFrame")

        db = db.append(self.to_frame())
        db.to_csv(path, index=False)

    def write(self, db_sentences):
        pass


class DocumentAnalyzer:

    def __init__(self, doc_id, model='en_vectors_web_lg'):
        self.nlp = spacy.load(model)
        self._doc_id = doc_id
        self.vocabulary_and_counts = {}
        self.document_metrics = DocumentMetrics(doc_id)

    def analyze(self, text):
        print("Processing document with Spacy...")
        doc = self.nlp(text)

        for sent in doc.sents:
            sent_analyzer = SentenceAnalyser()
            sent_analyzer.analyze()
            sent_analyzer.write()

        # for token in doc:
        #     tk_id = mapper_vocab.get(token.lemma_)
        #     if tk_id is None:
        #         mapper_vocab[token.lemma_] = len(mapper_vocab)

        #     if self.vocabulary_and_counts.get(tk_id):
        #         self.vocabulary_and_counts[tk_id] += 1
        #     else:
        #         self.vocabulary_and_counts[tk_id] = 1
    
    def to_dict(self):
        pass
    
    def to_frame(self):
        pass
    
    def to_csv(self):
        pass