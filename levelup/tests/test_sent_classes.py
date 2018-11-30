import spacy
import unittest
from levelup.scripts.basic_metrics import WordMetrics, SentenceMetrics
from levelup.scripts.analyzers import WordAnalyzer, SentenceAnalyser
from levelup.scripts.vocabulary import VocabularyMapper, VocabularyCounter

global text
text = 'Inactivation of multiple endocrine neoplasia (MEN) type 1 gene (Men1) results in \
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

class TestSentenceMetrics(unittest.TestCase):

    def setUp(self):
        self.raw_text = text

        npl = spacy.load('en')
        doc = npl(self.raw_text)
        self.tokens = [tk for tk in doc]
        self.mapper_vocab = VocabularyMapper({})
        self.vocab_counts = VocabularyCounter({})
        self.db_words = {}
        self.db_sentences = {}

        self.sents = []
        for i, sent in enumerate(doc.sents):
            dict_ = {
                "doc_id": 1,
                "sent_id": i + 10,
                "in_doc_sentence_index": i,
                "sentence": sent,
            }
            self.sents.append(dict_)
    
    def test_initialization(self):
        s1 = self.sents[0]
        s2 = self.sents[1]
        s3 = self.sents[2]

        analyzer1 = SentenceAnalyser(
            s1['doc_id'], s1['sent_id'], s1['in_doc_sentence_index'], s1['sentence'], 
            self.mapper_vocab, self.vocab_counts, self.db_words)
        analyzer2 = SentenceAnalyser(
            s2['doc_id'], s2['sent_id'], s2['in_doc_sentence_index'], s2['sentence'], 
            self.mapper_vocab, self.vocab_counts, self.db_words)
        analyzer3 = SentenceAnalyser(
            s3['doc_id'], s3['sent_id'], s3['in_doc_sentence_index'], s3['sentence'], 
            self.mapper_vocab, self.vocab_counts, self.db_words)

        analyzer1._check_words()
        analyzer2._check_words()
        analyzer3._check_words()

        df = analyzer1.to_frame()
        df = df.append(analyzer2.to_frame())
        df = df.append(analyzer3.to_frame())
        print(df[['document_id', 'sentence_id', 'word_ids']])


if __name__ == "__main__":
    unittest.main()