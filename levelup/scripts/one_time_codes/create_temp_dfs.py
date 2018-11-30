import pandas as pd

PATH_DB_DOCUMENTS = 'levelup/data/db_documents.csv'
PATH_DB_SENTENCES = 'levelup/data/db_sentences.csv'
PATH_DB_WORDS = 'levelup/data/db_words.csv'

db_words = pd.DataFrame(columns=[
    'word_id',
    'lemmatized_word',
    'pos_tag',
    'date_added',
    'num_appearance_cumulative',
    'num_appearance_daily',
    'num_appearance_weekly',
    'num_appearance_yearly',
    'difficulty'
])
db_words.to_csv(PATH_DB_WORDS, index=False)

db_sents = pd.DataFrame(columns=[
    'sentence_id',
    'document_id',
    'raw_text',
    'word_ids',
    'pos_tags',
    'pos_structure',
    'relative_pronouns',
    'tense',
    'difficulty'
])
db_sents.to_csv(PATH_DB_SENTENCES, index=False)

db_documents = pd.DataFrame(columns=[
    'document_id'
])
db_documents.to_csv(PATH_DB_DOCUMENTS, index=False)