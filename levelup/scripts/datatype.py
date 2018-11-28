import numpy as np
import pandas as pd
import spacy


class WordData:
    def __init__(self):
        self.cumulative_frequency = 0   # cumulative frequency of appearance of the word
        self._daily_frequency = 0       # trailing daily frequency of the word 
        self._weekly_frequency = 0      # trailing weekly frequency of the word
        self._monthly_frequency = 0     # trailing montly frequency of the word
        self._yearly_frequency = 0      # trailing yearly frequency of the word

    # Use properties to automatically update
    @property
    def daily_frequency(self):
        return self._daily_frequency
    
    @property
    def weekly_frequency(self):
        return self._weekly_frequency
    
    @property
    def monthly_frequency(self):
        return self._monthly_frequency
    
    @property
    def yearly_frequency(self):
        return self._yearly_frequency


class SentenceData:
    def __init__(self):
        self.pos_structures = []        # Use of part-of-speech structures
        self.relative_pronouns = []     # Use of relative pronouns
        self.tense_structures = []      # Use of certain tenses
        self.difficulty = 0             # Assigned measure of difficult

class DocumentData:
    def __init__(self):
        self._pos_structure_counts = 0
        self._relative_pronoun_counts = 0
        self._tense_structure_counts = 0

    @property
    def pos_structure_counts(self):
        return self._pos_structure_counts
    
    @property
    def relative_pronoun_counts(self):
        return self._relative_pronoun_counts
    
    @property
    def tense_structure_counts(self):
        return self._tense_structure_counts
