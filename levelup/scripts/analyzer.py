import numpy as np
import pandas as pd
import spacy
import json
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)

# Load vocabulary mapper
PATH_VOCAB = 'levelup/data/vocabulary.json'
with open(PATH_VOCAB, 'rb') as infile:
    mapper_vocab = json.load(infile)

# Load Document Frequency master file
PATH_DOCUMENT_FREQ = 'levelup/data/document_frequency.json'
with open(PATH_DOCUMENT_FREQ, 'rb') as infile:
    master_doc_freq = json.load(infile)


class DocumentAnalyzer:

    def __init__(self, doc_id, model='en_vectors_web_lg'):
        self.nlp = spacy.load(model)
        self._doc_id = doc_id
        self.vocabulary_and_counts = {}
        self.document_metrics = DocumentMetrics(doc_id)

    def analyze(self, text):
        print("Processing document with Spacy...")
        doc = self.nlp(text)

        for token in doc:
            tk_id = mapper_vocab.get(token.lemma_)
            if tk_id is None:
                mapper_vocab[token.lemma_] = len(mapper_vocab)

            if self.vocabulary_and_counts.get(tk_id):
                self.vocabulary_and_counts[tk_id] += 1
            else:
                self.vocabulary_and_counts[tk_id] = 1

class SentenceAnalyser:

    def __init__(self, sentence):
        sentence
    
    def check_structure(self):
        pass