import numpy as np
import pandas as pd
import spacy
import json
from levelup.scripts.basic_metrics import (
    WordMetrics, SentenceMetrics, DocumentMetrics)
from levelup.scripts.analyzers import WordAnalyzer, SentenceAnalyzer#, DocumentAnalyzer
from levelup.scripts.vocabulary import (
    VocabularyCounter, VocabularyMapper)
from levelup.scripts.custom_database import CSVDatabase, JSONDatabase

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
db_documents = CSVDatabase(PATH_DB_DOCUMENTS)
db_sents = CSVDatabase(PATH_DB_SENTENCES)
db_words = CSVDatabase(PATH_DB_WORDS)

# Load vocabulary mapper
mapper_vocab = JSONDatabase(PATH_MAPPER_VOCAB, wrapper=VocabularyMapper)
# with open(PATH_MAPPER_VOCAB, 'rb') as infile:
#     mapper_vocab = json.load(infile)
#     mapper_vocab = VocabularyMapper(mapper_vocab)

# Load vocabulary mapper
cumu_vocab_counts = JSONDatabase(PATH_CUMU_VOCAB_COUNTS, wrapper=VocabularyCounter)
# with open(PATH_CUMU_VOCAB_COUNTS, 'rb') as infile:
#     cumu_vocab_counts = json.load(infile)
#     cumu_vocab_counts = VocabularyCounter(cumu_vocab_counts)

# Load Document Frequency master file
with open(PATH_DOCUMENT_FREQ, 'rb') as infile:
    master_doc_freq = json.load(infile)

global document1
global document2
document1 = 'Inactivation of multiple endocrine neoplasia (MEN) type 1 gene (Men1) results in \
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

document2 = 'Intrinsically disordered proteins (IDPs) play important roles in many biological \
systems. Given the vast conformational space that IDPs can explore, the \
thermodynamics of the interactions with their partners is closely linked to their \
biological functions. Intrinsically disordered regions of Phe-Gly nucleoporins \
(FG Nups) that contain multiple phenylalanine-glycine repeats are of particular \
interest, as their interactions with transport factors (TFs) underlie the \
paradoxically rapid yet also highly selective transport of macromolecules \
mediated by the nuclear pore complex. Here, we used NMR and isothermal titration \
calorimetry to thermodynamically characterize these multivalent interactions. \
These analyses revealed that a combination of low per-FG motif affinity and the \
enthalpy-entropy balance prevents high-avidity interaction between FG Nups and \
TFs, whereas the large number of FG motifs promotes frequent FG-TF contacts, \
resulting in enhanced selectivity. Our thermodynamic model underlines the \
importance of functional disorder of FG Nups. It helps explain the rapid and \
selective translocation of TFs through the nuclear pore complex and further \
expands our understanding of the mechanisms of "fuzzy" interactions involving \
IDPs.'


def process_sentences(text):
    nlp = spacy.load('en')
    doc = nlp(text)
    sentences = [sent for sent in doc.sents]

    for i, s in enumerate(sentences):
        print('Processing sentence {:d}'.format(i))
        sent_analyzer = SentenceAnalyzer(0, i+10, i, s, 
            mapper_vocab, cumu_vocab_counts, db_words)
        sent_analyzer.analyze()
        sent_analyzer.write2csvdb(db_sents)

    # mapper_vocab.write()
    # cumu_vocab_counts.write()

    print('Vocabulary (length={:d}):'.format(len(mapper_vocab)))
    print(mapper_vocab.json)
    print('\n')

    print('Cumulative Vocabulary Counts (length={:d}):'.format(len(cumu_vocab_counts)))
    print(cumu_vocab_counts.json)
    print('\n')

    print('Word Database (length={:d}) (unique words={:d}):'\
        .format(len(db_words), int(db_words.df['word_id'].nunique())))
    print(db_words.df[['word_id', 'lemmatized_word', 'pos_tag', 'date_added']])
    print('\n')

    print('Sentence Database (length={:d})'.format(len(db_sents)))
    print(db_sents.df[['document_id', 'sentence_id', 'raw_text', 'word_ids']])
    print('\n')

print("========== Men1 paper ==========")
process_sentences(document1)

print("========== NPC paper ==========")
process_sentences(document2)