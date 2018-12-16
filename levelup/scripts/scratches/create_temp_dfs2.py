import pandas as pd
import spacy
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics
)

text = 'Inactivation of multiple endocrine neoplasia'
nlp = spacy.load('en')
doc = nlp(text)
tks = [tk for tk in doc]
sents = [sent for sent in doc.sents]
token = tks[0]
sentence = sents[0]

wmetrics = WordMetrics(None, token)
smetrics = SentenceMetrics(None, None, None, sentence)
dmetrics = DocumentMetrics(None)

PATH_DB_DOCUMENTS = 'levelup/data/db_documents.csv'
PATH_DB_SENTENCES = 'levelup/data/db_sentences.csv'
PATH_DB_WORDS = 'levelup/data/db_words.csv'

db_words = pd.DataFrame(columns=list(wmetrics.__dict__.keys()))
db_words.to_csv(PATH_DB_WORDS, index=False)

db_sents = pd.DataFrame(columns=list(smetrics.__dict__.keys()))
db_sents.to_csv(PATH_DB_SENTENCES, index=False)

db_documents = pd.DataFrame(columns=list(dmetrics.__dict__.keys()))
db_documents.to_csv(PATH_DB_DOCUMENTS, index=False)