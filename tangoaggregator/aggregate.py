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
TABLE_WORDBASE = 'single_word_wordbase'
TABLE_WORD_NUM_APPR = 'single_word_wordfrequency'
TABLE_WORD_RANKING = 'single_word_wordrank'
TABLE_WORD_EXAMPLE = 'single_word_wordexample'
TABLE_NCHUNKBASE = 'single_word_nchunkbase'
TABLE_NCHUNK_NUM_APPR = 'single_word_nchunkfrequency'
TABLE_NCHUNK_RANKING = 'single_word_nchunkrank'
TABLE_NCHUNK_EXAMPLE = 'single_word_nchunkexample'

# Connect to backend database
try:
    engine_backend = create_engine(BACKEND_DB_PATH)
    engine_django = create_engine(DJANGO_DB_PATH)
    # print("Successfully connected to Backend DB...")

    func.update_wordbase(engine_backend, engine_django, table=TABLE_WORDBASE)
    func.update_word_num_appr(engine_backend, engine_django, table=TABLE_WORD_NUM_APPR)
    func.update_word_rank(engine_backend, engine_django, table=TABLE_WORD_RANKING)
    func.update_word_examples(engine_backend, engine_django, table=TABLE_WORD_EXAMPLE)

    func.update_nchunkbase(engine_backend, engine_django, table=TABLE_NCHUNKBASE)
    func.update_nchunk_num_appr(engine_backend, engine_django, table=TABLE_NCHUNK_NUM_APPR)
    func.update_nchunk_rank(engine_backend, engine_django, table=TABLE_NCHUNK_RANKING)
    func.update_nchunk_examples(engine_backend, engine_django, table=TABLE_NCHUNK_EXAMPLE)


except Exception as e:
    print("Insertion session failed: {}".format(e))


