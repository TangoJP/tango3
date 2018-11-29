import numpy as np
import pandas as pd
import spacy
import json
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)

PATH_DB_DOCUMENTS = 'levelup/data/db_documents.csv'
PATH_DB_SENTENCES = 'levelup/data/db_sentences.csv'
PATH_DB_WORDS = 'levelup/data/db_words.csv'
PATH_VOCAB = 'levelup/data/vocabulary.json'
PATH_DOCUMENT_FREQ = 'levelup/data/document_frequency.json'

# Load databases
db_documents = pd.read_csv(PATH_DB_DOCUMENTS)
db_sents = pd.read_csv(PATH_DB_SENTENCES)
db_words = pd.read_csv(PATH_DB_WORDS)

# Load vocabulary mapper
with open(PATH_VOCAB, 'rb') as infile:
    mapper_vocab = json.load(infile)

# Load Document Frequency master file
with open(PATH_DOCUMENT_FREQ, 'rb') as infile:
    master_doc_freq = json.load(infile)


class WordAnalyser:
    def analyze(self, token):
        pass
    
    def write(self):
        pass
    
class SentenceAnalyser:

    def __init__(self, 
                 doc_id, 
                 sent_id, 
                 in_doc_sentence_index,
                 sentence,
                 vocab_mapper):
        """
        sentence : Spacy "sentence" from doc iterator
        """
        # Attribute initialization and/or declarations
        self.sentence = sentence
        self.vocab_mapper = vocab_mapper
        self.metrics = SentenceMetrics(
            doc_id, sent_id, in_doc_sentence_index, self.sentence
        )

    def _deconstruct(self):
        for token in self.sentence:
            # Analyze the token and write it out to a db (*plcholder code)
            word_analyzer = WordAnalyser()
            word_analyzer.analyze(token)
            word_analyzer.write()

            self.vocab_mapper.insert_if_new(token.lemma_)
            # if self.vocab_mapper.get(token.lemma_) is None:
            #     self.vocab_mapper[token.lemma_] = len(self.vocab_mapper)    # Replace with another API
            self.metrics._word_ids.append(self.vocab_mapper[token.lemma_])
            self.metrics._pos_tags.append(token.tag_)

    def _check_pos_structure(self):
        pass
    
    def write2DataFrame(self, db):
        """
        db : Database in DataFrame format (for now)
        """
        dict_attrs = {
            "sentence_id": self.metrics._sentence_id,
            "document_id": self.metrics._doc_id,
            "in_doc_sentence_index": self.metrics._in_doc_sentence_index,
            "raw_text": self.metrics.raw_text,
            "word_ids": self.metrics._word_ids,
            "pos_tags": self.metrics._pos_tags,
            "pos_structure": self.metrics._pos_structure,
            "relative_pronouns": self.metrics._relative_pronouns,
            "tense": self.metrics._tense,
            "difficulty": self.metrics._difficualty
        }
        df = pd.DataFrame(dict_attrs)
        db = db.append(df, axis=0)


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