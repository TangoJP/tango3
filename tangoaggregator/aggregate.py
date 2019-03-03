import pandas as pd
import psycopg2
from sqlalchemy import create_engine, inspect
from tangoaggregator.sql_queries import queries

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

# Connect to backend database
try:
    engine_backend = create_engine(BACKEND_DB_PATH)
    print("Successfully connected to Backend DB...")

    print('Retrieving aggregated appearance data...')
    df_word_num_appr = pd.read_sql(queries.word_num_appr, engine_backend)
    df_word_num_appr['frequency_score'] = \
        0.6*df_word_num_appr['num_appr_7days'] \
      + 0.3*df_word_num_appr['num_appr_30days'] \
      + 0.1*df_word_num_appr['num_appr_1year']

    df_nchunk_num_appr = pd.read_sql(queries.nchunk_num_appr, engine_backend)
    df_nchunk_num_appr['frequency_score'] = \
        0.6*df_nchunk_num_appr['num_appr_7days'] \
      + 0.3*df_nchunk_num_appr['num_appr_30days'] \
      + 0.1*df_nchunk_num_appr['num_appr_1year']


    print('Retrieving aggregated ranking data...')
    df_word_ranking = pd.read_sql(queries.word_ranking, engine_backend)
    df_nchunk_ranking = pd.read_sql(queries.nchunk_ranking, engine_backend)

    print("... Data retrieval complete.")

except Exception as e:
    print("Backend DB connection failed: {}".format(e))


# Connect to django (test) database
TABLE_WORD_NUM_APPR = 'single_word_wordfrequency'
TABLE_WORD_RANKING = 'single_word_wordrank'
TABLE_NCHUNK_NUM_APPR = 'single_word_nchunkfrequency'
TABLE_NCHUNK_RANKING = 'single_word_nchunkrank'

try:
    # conn_django = psycopg2.connect(**DJANGO_DB_CONFIG)
    print("Successfully connected to Django DB...")

    # Replace with new data
    engine_backend = create_engine(DJANGO_DB_PATH)

    print('Inserting retrieved appearance data...')
    df_word_num_appr.to_sql(TABLE_WORD_NUM_APPR, engine_backend, if_exists='replace', index=False)
    df_nchunk_num_appr.to_sql(TABLE_NCHUNK_NUM_APPR, engine_backend, if_exists='replace', index=False)

    print('Inserting retrieved ranking data...')
    df_word_ranking.to_sql(TABLE_WORD_RANKING, engine_backend, if_exists='replace', index=False)
    df_nchunk_ranking.to_sql(TABLE_NCHUNK_RANKING, engine_backend, if_exists='replace', index=False)

    # conn_django.close()
    print("...Data insertoion complete.")

except Exception as e:
    print("Django DB connection failed: {}".format(e))


