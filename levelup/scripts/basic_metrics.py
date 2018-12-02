import numpy as np
import pandas as pd
import spacy
import datetime as dt

class WordMetrics:
    def __init__(self, word_id, token):
        self.word_id = word_id
        self.lemmatized_word = token.lemma_
        self.num_characters = len(self.lemmatized_word)
        self.pos_tag = token.tag_
        self.ent_type = token.ent_type_
        self.is_punct = token.is_punct
        self.is_bracket = token.is_bracket
        self.is_quote = token.is_quote
        self.is_currency = token.is_currency
        self.prob = token.prob
        # self._num_appearance_cumulative = 0  # cumulative frequency of appearance of the word
        # self._num_appearance_daily = 0       # trailing daily frequency of the word 
        # self._num_appearance_weekly = 0      # trailing weekly frequency of the word
        # self._num_appearance_weekly = 0     # trailing montly frequency of the word
        # self._num_appearance_yearly = 0      # trailing yearly frequency of the word
        self.difficulty = 0
        self.date_added = dt.datetime.now()
        
class SentenceMetrics:
    def __init__(self, doc_id, sent_id, in_doc_sentence_index, sentence):
        """
        sentence : Spacy "sentence" from doc iterator
        """
        self.document_id = doc_id
        self.sentence_id = sent_id
        self.in_doc_sentence_index = in_doc_sentence_index
        self.raw_text = sentence.text
        self.num_characters = len(self.raw_text)
        self.word_ids = []
        self.pos_tags = []
        self.ent_types = []
        self.pos_structure = ""        # Use of part-of-speech structures
        self.relative_pronouns = []    # Use of relative pronouns
        self.tense = ""                # Tense of the sentence
        self.difficualty = 0           # Assigned measure of difficult        
        self.date_added = dt.datetime.now()

class DocumentMetrics:
    def __init__(self, doc_id):
        self.document_id = doc_id
        self.num_characters = 0     # w/o white spaces
        self.num_words = 0
        self.num_sentences = 0
        self.pos_structure_counts = {
            "SV": 0,
            "SVC": 0,
            "SVO": 0,
            "SVOO": 0,
            "SVOC": 0
        }
        self.relative_pronoun_counts = {
            "which": 0,     # the book which I bought
            "that": 0,      # the person that I saw
            "where": 0,     # the place where...
            "when": 0,      # the time when...
            "whom": 0,      # to whom...
            "why": 0,       # the reason why...
            "how": 0        # the way how...
        }
        self.counts = {
            "present_perfect": 0,               # I have finished...
            "present_perfect_continuous": 0,    # It's been raining
            "past_perfect": 0,                  # I had done...
            "past_perfect_continuous": 0,       # I had been reading...
            "future_continuous": 0,             # I will be doing...
            "future_perfect": 0,                # I will have finished... by...
            "future_perfect_continuous": 0      # I will ahve been reading for...
        }  
        self.difficulty = 0
        self.date_added = dt.datetime.now()
