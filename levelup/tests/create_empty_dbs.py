import pandas as pd
import spacy
import json
from levelup.scripts.retired.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import CSVDatabase, JSONDatabase


# PATH_TESTDATA_ROOT = 'levelup/tests/test_data/'
# PATH_DB_DOCUMENTS = PATH_TESTDATA_ROOT + 'db_documents.csv'
# PATH_DB_SENTENCES = PATH_TESTDATA_ROOT + 'db_sentences.csv'
# PATH_DB_WORDS = PATH_TESTDATA_ROOT + 'db_words.csv'

# PATH_MAPPER_VOCAB = PATH_TESTDATA_ROOT + 'mapper_vocabulary.json'
# PATH_CUMU_VOCAB_COUNTS = PATH_TESTDATA_ROOT + 'cumulative_vocab_counts.json'


def create_empty_csvdbs(PATH_DB_WORDS, PATH_DB_SENTENCES, PATH_DB_DOCUMENTS):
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

    db_words = pd.DataFrame(columns=list(wmetrics.__dict__.keys()))
    db_words.to_csv(PATH_DB_WORDS, index=False)

    db_sents = pd.DataFrame(columns=list(smetrics.__dict__.keys()))
    db_sents.to_csv(PATH_DB_SENTENCES, index=False)

    db_documents = pd.DataFrame(columns=list(dmetrics.__dict__.keys()))
    db_documents.to_csv(PATH_DB_DOCUMENTS, index=False)


def create_empty_jsondbs(PATH_MAPPER_VOCAB, PATH_CUMU_VOCAB_COUNTS):
    # mapper_vocab = JSONDatabase(PATH_MAPPER_VOCAB, wrapper=VocabularyMapper)
    mapper_vocab = VocabularyMapper({})
    with open(PATH_MAPPER_VOCAB, 'w') as outfile:
            json.dump(mapper_vocab, outfile)
    # mapper_vocab.write2json(PATH_MAPPER_VOCAB)

    cumu_vocab_counts = JSONDatabase(PATH_CUMU_VOCAB_COUNTS, wrapper=VocabularyCounter)
    cumu_vocab_counts.data = VocabularyCounter({})
    cumu_vocab_counts.write()


### END