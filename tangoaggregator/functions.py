import pandas as pd
from tangoaggregator import queries

def update_wordbase(engine_backend, engine_django, table='single_word_wordbase'):
    try:
        print('Retrieving aggregated basic word data...')
        df_words_cuurent = pd.read_sql(queries.wordbase_existing, engine_django)
        df_words_backend = pd.read_sql(queries.wordbase_backend, engine_backend)
        word_ids_current = list(df_words_cuurent['word_id']) if not df_words_cuurent.empty else []
        df_words2insert = df_words_backend[~df_words_backend['word_id'].isin(word_ids_current)]
        # print(df_words2insert.head())

        if not df_words2insert.empty:
            print('Inserting basic word data...')
            df_words2insert.to_sql(table, engine_django, if_exists='replace', index=False)
        else:
            print("No basic word info to insert at this time...")

    except Exception as e:
        print('Updating {} failed: {}'.format(table, e))


def update_word_num_appr(engine_backend, engine_django, table='single_word_wordfrequency'):
    try:
        print('Retrieving aggregated word appearance data...')
        df_word_num_appr = pd.read_sql(queries.word_num_appr, engine_backend)
        df_word_num_appr['frequency_score'] = \
            0.6*df_word_num_appr['num_appr_7days'] \
        + 0.3*df_word_num_appr['num_appr_30days'] \
        + 0.1*df_word_num_appr['num_appr_1year']

        print('Inserting word appearance data...')
        df_word_num_appr.to_sql(table, engine_django, if_exists='replace', index=False)

    except Exception as e:
        print('Updating {} failed: {}'.format(table, e))


def update_word_rank(engine_backend, engine_django, table='single_word_wordrank'):
    try:
        print('Retrieving aggregated word ranking data...')
        df_word_ranking = pd.read_sql(queries.word_ranking, engine_backend)
        
        print('Inserting word ranking data...')
        df_word_ranking.to_sql(table, engine_django, if_exists='replace', index=False)

    except Exception as e:
        print('Updating {} failed: {}'.format(table, e))
    

def update_word_examples(engine_backend, engine_django, table='single_word_wordexample'):
    try:
        print('Retrieving word examples...')
        df_word_example = pd.read_sql(queries.sent_word_example, engine_backend)

        # Implement function to add link and categories
        
        print('Inserting word examples...')
        df_word_example.to_sql(table, engine_django, if_exists='replace', index=False)

    except Exception as e:
        print('Updating {} failed: {}'.format(table, e))




# Noun Chunk Functions
def update_nchunkbase(engine_backend, engine_django, table='single_word_nchunkbase'):
    try:
        print('Retrieving aggregated basic noun chunk data...')
        df_nchunks_cuurent = pd.read_sql(queries.nchunkbase_existing, engine_django)
        df_nchunks_backend = pd.read_sql(queries.nchunkbase_backend, engine_backend)
        nchunk_ids_current = list(df_nchunks_cuurent['nchunk_id']) if not df_nchunks_cuurent.empty else []
        df_nchunks2insert = df_nchunks_backend[~df_nchunks_backend['nchunk_id'].isin(nchunk_ids_current)]
        # print(df_nchunks2insert.head())

        if not df_nchunks2insert.empty:
            print('Inserting basic noun chunk data...')
            df_nchunks2insert.to_sql(table, engine_django, if_exists='replace', index=False)
        else:
            print("No basic noun chunk info to insert at this time...")

    except Exception as e:
        print('Updating {} failed: {}'.format(table, e))
        

def update_nchunk_num_appr(engine_backend, engine_django, table='single_word_nchunkfrequency'):
    try:
        print('Retrieving aggregated noun_chunk appearance data...')
        df_nchunk_num_appr = pd.read_sql(queries.nchunk_num_appr, engine_backend)
        df_nchunk_num_appr['frequency_score'] = \
            0.6*df_nchunk_num_appr['num_appr_7days'] \
        + 0.3*df_nchunk_num_appr['num_appr_30days'] \
        + 0.1*df_nchunk_num_appr['num_appr_1year']

        print('Inserting noun_chunk (phrase) appearance data...')
        df_nchunk_num_appr.to_sql(table, engine_django, if_exists='replace', index=False)

    except Exception as e:
        print('Updating {} failed: {}'.format(table, e))


def update_nchunk_rank(engine_backend, engine_django, table='single_word_nchunkrank'):
    try:
        print('Retrieving aggregated noun_chunk (phrase) ranking data...')
        df_nchunk_ranking = pd.read_sql(queries.nchunk_ranking, engine_backend)

        print('Inserting noun_chunk (phrase) ranking data...')
        df_nchunk_ranking.to_sql(table, engine_django, if_exists='replace', index=False)

    except Exception as e:
        print('Updating {} failed: {}'.format(table, e))


def update_nchunk_examples(engine_backend, engine_django, table=''):
    try:
        print('Retrieving noun_chunk (phrase) examples...')
        df_nchunk_example = pd.read_sql(queries.sent_nchunk_example, engine_backend)

        print('Inserting noun_chunk (phrase) examples...')
        df_nchunk_example.to_sql(table, engine_django, if_exists='replace', index=False)

    except Exception as e:
        print('Updating {} failed: {}'.format(table, e))