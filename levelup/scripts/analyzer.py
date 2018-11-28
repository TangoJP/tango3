import numpy as np
import pandas as pd
import spacy
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)

class DocumentAnalyzer:

    def __init__(self, doc_id, model='en_vectors_web_lg'):
        self.nlp = spacy.load(model)
        self._doc_id = doc_id
        self.document_metrics = DocumentMetrics(doc_id)

    def analyze(self, text):
        print("Processing document with Spacy...")
        doc = self.nlp(text)

        self.doc = doc

class SentenceAnalyser:

    def __init__(self, sentence):
        sentence
    
    def check_structure(self):
        pass