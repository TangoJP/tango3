import spacy
import unittest
from levelup.scripts.basic_metrics import WordMetrics
from levelup.scripts.analyzers import WordAnalyzer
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

class TestWordMetrics(unittest.TestCase):

    def setUp(self):
        self.raw_text = text

        npl = spacy.load('en')
        doc = npl(self.raw_text)
        self.tokens = [tk for tk in doc]
        self.mapper_vocab = VocabularyMapper({})

    def test_initialization(self):
        word_id1 = self.mapper_vocab.get_word_id(self.tokens[0].lemma_)
        word_id2 = self.mapper_vocab.get_word_id(self.tokens[2].lemma_)

        metrics1 = WordMetrics(word_id1, self.tokens[0])
        metrics2 = WordMetrics(word_id2, self.tokens[1])

        self.assertTrue(len(self.mapper_vocab) > 0)
        self.assertEqual(self.tokens[0].lemma_, metrics1._lemmatized_word)
        self.assertEqual(self.tokens[1].lemma_, metrics2._lemmatized_word)

        print('='*10, 'Testing WordMetrics Initialization', '='*10)
        print("Checked token1: {}".format(metrics1._lemmatized_word))
        print("pos tag1: {}".format(metrics1._pos_tag))
        print("date added1: {}".format(metrics1._date_added))
        print("difficulty1: {}".format(metrics1.difficulty))
        print('\n')
        print("Checked token2: {}".format(metrics2._lemmatized_word))
        print("pos tag2: {}".format(metrics2._pos_tag))
        print("date added2: {}".format(metrics2._date_added))
        print("difficulty2: {}".format(metrics2.difficulty))


class TestWordAnalyzer(unittest.TestCase):
    def setUp(self):
        self.raw_text = text

        npl = spacy.load('en')
        doc = npl(self.raw_text)
        self.tokens = [tk for tk in doc]
        self.mapper_vocab = VocabularyMapper({})

    def test_initialization(self):
        tk1 = self.tokens[0]
        tk2 = self.tokens[1]
        tk3 = self.tokens[2]

        self.assertEqual(len(self.mapper_vocab), 0)

        analyzer1 = WordAnalyzer(tk1, self.mapper_vocab, None)  #db_words is ignored for now
        self.assertEqual(len(self.mapper_vocab), 1)

        analyzer2 = WordAnalyzer(tk2, self.mapper_vocab, None)  #db_words is ignored for now
        self.assertEqual(len(self.mapper_vocab), 2)
        
        analyzer3 = WordAnalyzer(tk3, self.mapper_vocab, None)  #db_words is ignored for now
        self.assertEqual(len(self.mapper_vocab), 3)

        self.assertEqual('inactivation', analyzer1._word_metrics._lemmatized_word)
        self.assertEqual('of', analyzer2._word_metrics._lemmatized_word)
        self.assertEqual('multiple', analyzer3._word_metrics._lemmatized_word)

        print('='*10, 'Testing WordAnalyzer Initialization', '='*10)
        print("Checked token1: {}".format(analyzer1._word_metrics._lemmatized_word))
        print("pos tag1: {}".format(analyzer1._word_metrics._pos_tag))
        print("date added1: {}".format(analyzer1._word_metrics._date_added))
        print("difficulty1: {}".format(analyzer1._word_metrics.difficulty))
        print('\n')
        print("Checked token2: {}".format(analyzer2._word_metrics._lemmatized_word))
        print("pos tag2: {}".format(analyzer2._word_metrics._pos_tag))
        print("date added2: {}".format(analyzer2._word_metrics._date_added))
        print("difficulty2: {}".format(analyzer2._word_metrics.difficulty))
        print('\n')
        print("Checked token3: {}".format(analyzer3._word_metrics._lemmatized_word))
        print("pos tag3: {}".format(analyzer3._word_metrics._pos_tag))
        print("date added3: {}".format(analyzer3._word_metrics._date_added))
        print("difficulty3: {}".format(analyzer3._word_metrics.difficulty))



if __name__ == "__main__":
    unittest.main()