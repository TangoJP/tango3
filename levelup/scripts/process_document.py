import numpy as np
import pandas as pd
import spacy
import json
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)
from levelup.scripts.analyzers import WordAnalyzer, SentenceAnalyzer#, DocumentAnalyzer
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)


PATH_DATA_ROOT = 'levelup/data/'
PATH_DB_DOCUMENTS = 'levelup/data/db_documents.csv'
PATH_DB_SENTENCES = 'levelup/data/db_sentences.csv'
PATH_DB_WORDS = 'levelup/data/db_words.csv'
PATH_MAPPER_VOCAB = 'levelup/data/mapper_vocabulary.json'
PATH_CUMU_VOCAB_COUNTS = 'levelup/data/cumulative_vocab_counts.json'
PATH_DOCUMENT_FREQ = 'levelup/data/document_frequency.json'

# Load databases
global db_documents
global db_sents
global db_words
db_documents = pd.read_csv(PATH_DB_DOCUMENTS)
db_sents = pd.read_csv(PATH_DB_SENTENCES)
db_words = pd.read_csv(PATH_DB_WORDS)

# Load vocabulary mapper
with open(PATH_MAPPER_VOCAB, 'rb') as infile:
    mapper_vocab = json.load(infile)
    mapper_vocab = VocabularyMapper(mapper_vocab)

# Load vocabulary mapper
with open(PATH_CUMU_VOCAB_COUNTS, 'rb') as infile:
    cumu_vocab_counts = json.load(infile)
    cumu_vocab_counts = VocabularyCounter(cumu_vocab_counts)

# Load Document Frequency master file
with open(PATH_DOCUMENT_FREQ, 'rb') as infile:
    master_doc_freq = json.load(infile)

global document
document = 'Inactivation of multiple endocrine neoplasia (MEN) type 1 gene (Men1) results in \
development of multiple endocrine tumors in Men1(+/-) mice and in humans. \
Intriguingly, loss of the wild-type retinoblastoma 1 (Rb) gene also leads to \
MEN-like phenotype in Rb(+/-) mice. To evaluate potential genetic interactions \
between these genes, we prepared and characterized Men1(+/-)Rb(+/-) compound mice \
in parallel with their parental genotypes. Men1 and Rb did not cooperate in tumor \
suppression, as demonstrated by comparable survival rates of Rb(+/-) and \
Men1(+/-)Rb(+/-) mice, absence of tumor growth acceleration and lack of novel \
neoplasms. Notably, the loss of the remaining copy of the wild-type Men1 and Rb \
was mutually exclusive in all tumors of Men1(+/-)Rb(+/-) mice, including \
pituitary anterior lobe and adrenal medulla neoplasms shared by Rb- and \
Men1-deficient phenotypes. Down-regulation of Men1 targets p18 and p27 and \
increased presence of phosphorylated-Rb were observed in Men1-deficient \
pheochromocytomas of Men1(+/-)Rb(+/-) and Men1(+/-) mice. At the same time, the \
RNA interference (RNAi) knock-down of Men1 mRNA resulted in increased apoptosis \
of Rb-deficient medullary thyroid carcinoma cells. These results demonstrate \
that, depending on cell lineage context, combined Men1 and Rb deficiency may be \
either redundant or detrimental to neoplastic growth. Identification of cell \
lineage-specific interactions between Men1 and Rb may have important implications \
for development of rationally designed therapeutic approaches.'

nlp = spacy.load('en')
doc = nlp(document)
sentences = [sent for sent in doc.sents]

print('Vocabulary:')
print(mapper_vocab)
print('\n')

print('Cumulative Vocabulary Counts:')
print(cumu_vocab_counts)
print('\n')

print('Word Database:')
print(db_words)
print('\n')

for i, s in enumerate(sentences):
    print('Processing sentence {:d}'.format(i))
    sent_analyzer = SentenceAnalyzer(0, i+10, i, s, 
        mapper_vocab, cumu_vocab_counts, db_words)
    sent_analyzer.analyze()

    db_words = db_words.append(sent_analyzer._db_words)

    sent_df = sent_analyzer.to_frame()
    db_sents = db_sents.append(sent_df)

print('Vocabulary (length={:d}):'.format(len(mapper_vocab)))
print(mapper_vocab)
print('\n')

print('Cumulative Vocabulary Counts (length={:d}):'.format(len(cumu_vocab_counts)))
print(cumu_vocab_counts)
print('\n')

print('Word Database (length={:d}) (unique words={:d}):'\
    .format(len(db_words), int(db_words['word_id'].nunique())))
print(db_words[['word_id', 'lemmatized_word', 'pos_tag', 'date_added']])
print('\n')

print('Sentence Database (length={:d})'.format(len(db_sents)))
print(db_sents[['document_id', 'sentence_id', 'raw_text', 'word_ids']])
print('\n')