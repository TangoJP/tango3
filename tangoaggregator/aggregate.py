import pandas as pd
import psycopg2
from sqlalchemy import create_engine, inspect
from tangoaggregator import queries
import tangoaggregator.functions as func

BACKEND_DB_CONFIG = {
    'host': 'localhost',
    'database': 'levelup_test_run',
    'user': 'postgres',
    'password': 'postgres'
}

DJANGO_DB_CONFIG = {
    'host': 'localhost',
    'database': 'django_test_copy',
    'user': 'postgres',
    'password': 'postgres'
}


BACKEND_DB_PATH = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_test_run'
DJANGO_DB_PATH = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/django_test_copy'

# Connect to django (test) database
TABLE_WORD_NUM_APPR = 'single_word_wordfrequency'
TABLE_WORD_RANKING = 'single_word_wordrank'
TABLE_WORD_EXAMPLE = 'single_word_wordexample'
TABLE_NCHUNK_NUM_APPR = 'single_word_nchunkfrequency'
TABLE_NCHUNK_RANKING = 'single_word_nchunkrank'
TABLE_NCHUNK_EXAMPLE = 'single_word_nchunkexample'

# Connect to backend database
try:
    engine_backend = create_engine(BACKEND_DB_PATH)
    engine_django = create_engine(DJANGO_DB_PATH)
    # print("Successfully connected to Backend DB...")

    func.update_word_num_appr(engine_backend, engine_django, table=TABLE_WORD_NUM_APPR)
    func.update_word_rank(engine_backend, engine_django, table=TABLE_WORD_RANKING)
    func.update_word_examples(engine_backend, engine_django, table=TABLE_WORD_EXAMPLE)

    func.update_nchunk_num_appr(engine_backend, engine_django, table=TABLE_NCHUNK_NUM_APPR)
    func.update_nchunk_rank(engine_backend, engine_django, table=TABLE_NCHUNK_RANKING)
    func.update_nchunk_examples(engine_backend, engine_django, table=TABLE_NCHUNK_EXAMPLE)

    # print('Retrieving aggregated appearance data...')

    # df_word_num_appr = pd.read_sql(queries.word_num_appr, engine_backend)
    # df_word_num_appr['frequency_score'] = \
    #     0.6*df_word_num_appr['num_appr_7days'] \
    #   + 0.3*df_word_num_appr['num_appr_30days'] \
    #   + 0.1*df_word_num_appr['num_appr_1year']

    # df_nchunk_num_appr = pd.read_sql(queries.nchunk_num_appr, engine_backend)
    # df_nchunk_num_appr['frequency_score'] = \
    #     0.6*df_nchunk_num_appr['num_appr_7days'] \
    #   + 0.3*df_nchunk_num_appr['num_appr_30days'] \
    #   + 0.1*df_nchunk_num_appr['num_appr_1year']

    # print('Retrieving aggregated ranking data...')
    # df_word_ranking = pd.read_sql(queries.word_ranking, engine_backend)
    # df_nchunk_ranking = pd.read_sql(queries.nchunk_ranking, engine_backend)

    # print("... Data retrieval complete.")

# except Exception as e:
    # print("Backend DB connection failed: {}".format(e))


# try:
    # print("Successfully connected to Django DB...")

    # Replace with new data
    # engine_django = create_engine(DJANGO_DB_PATH)

    # print('Inserting retrieved appearance data...')
    # df_word_num_appr.to_sql(TABLE_WORD_NUM_APPR, engine_django, if_exists='replace', index=False)
    # df_nchunk_num_appr.to_sql(TABLE_NCHUNK_NUM_APPR, engine_django, if_exists='replace', index=False)

    # print('Inserting retrieved ranking data...')
    # df_word_ranking.to_sql(TABLE_WORD_RANKING, engine_django, if_exists='replace', index=False)
    # df_nchunk_ranking.to_sql(TABLE_NCHUNK_RANKING, engine_django, if_exists='replace', index=False)

    # print("...Data insertoion complete.")

except Exception as e:
    print("Insertion session failed: {}".format(e))


