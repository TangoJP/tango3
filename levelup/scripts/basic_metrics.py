import numpy as np
import pandas as pd
import spacy


class WordMetrics:
    def __init__(self, word_id):
        self._word_id = word_id
        self._num_appearance_cumulative = 0  # cumulative frequency of appearance of the word
        self._num_appearance_daily = 0       # trailing daily frequency of the word 
        self._num_appearance_weekly = 0      # trailing weekly frequency of the word
        self._num_appearance_monthly = 0     # trailing montly frequency of the word
        self._num_appearance_yearly = 0      # trailing yearly frequency of the word


class SentenceMetrics:
    def __init__(self, _doc_id, sent_id):
        self._doc_id = _doc_id
        self._sentence_id = sent_id
        self.pos_structures = []        # Use of part-of-speech structures
        self.relative_pronouns = []     # Use of relative pronouns
        self.tense = []                 # Tense of the sentence
        self.difficulty = 0             # Assigned measure of difficult


class DocumentMetrics:
    def __init__(self, doc_id):
        self._doc_id = doc_id
        self.vocabulary_lemma = {}
        self.num_characters = 0     # w/o white spaces
        self.num_words = 0
        self.num_sentences = 0
        self.num_tokens = 0
        self._pos_structure_counts = {
            "SV": 0,
            "SVC": 0,
            "SVO": 0,
            "SVOO": 0,
            "SVOC": 0
        }
        self._relative_pronoun_counts = {
            "which": 0,     # the book which I bought
            "that": 0,      # the person that I saw
            "where": 0,     # the place where...
            "when": 0,      # the time when...
            "whom": 0,      # to whom...
            "why": 0,       # the reason why...
            "how": 0        # the way how...
        }
        self._tense_structure_counts = {
            "present_perfect": 0,               # I have finished...
            "present_perfect_continuous": 0,    # It's been raining
            "past_perfect": 0,                  # I had done...
            "past_perfect_continuous": 0,       # I had been reading...
            "future_continuous": 0,             # I will be doing...
            "future_perfect": 0,                # I will have finished... by...
            "future_perfect_continuous": 0      # I will ahve been reading for...
        }  
        self.difficulty = 0
