import pandas as pd
import psycopg2
from sqlalchemy import create_engine, inspect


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

sql_num_appr = '''
SELECT
	distinct(base.word_id),
	seven_day.num_appr_7days,
	thirty_day.num_appr_30days,
	one_year.num_appr_1year
FROM word_appearance base
LEFT JOIN 
	(SELECT 
		word_id, 
		count(sentence_id) as num_appr_7days
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '7 days'
	GROUP BY word_id) seven_day
on base.word_id = seven_day.word_id
LEFT JOIN 
	(SELECT 
		word_id, 
		count(sentence_id) as num_appr_30days
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '30 days'
	GROUP BY word_id) thirty_day
on base.word_id = thirty_day.word_id
LEFT JOIN 
	(SELECT 
		word_id, 
		count(sentence_id) as num_appr_1year
	FROM word_appearance
	WHERE date_appearance >= NOW() - interval '1 year'
	GROUP BY word_id) one_year
on base.word_id = one_year.word_id
ORDER BY 1;
'''

BACKEND_DB_PATH = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_test_run'
DJANGO_DB_PATH = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/django_test_copy'

# Connect to backend database
try:
    engine_backend = create_engine(BACKEND_DB_PATH)
    # conn_backend = psycopg2.connect(**BACKEND_DB_CONFIG)
    print("Successfully connected to Backend DB...")

    print('Retrieving aggregated data...')
    df = pd.read_sql(sql_num_appr, engine_backend) #conn_backend)
    df['frequency_score'] = 0.6*df['num_appr_7days'] + 0.3*df['num_appr_30days'] + 0.1*df['num_appr_1year']

    # curr = conn_backend.cursor()
    # curr.execute(sql_num_appr)
    # res = curr.fetchone()
    # print(df)

    # conn_backend.close()
    print("... Backend connection closed.")

except Exception as e:
    print("Backend DB connection failed: {}".format(e))


# Connect to django (test) database
TABLE_NAME = 'single_word_wordfrequency'
try:
    # conn_django = psycopg2.connect(**DJANGO_DB_CONFIG)
    print("Successfully connected to Django DB...")

    # Clear the table
    # print("Truncating %s table" % TABLE_NAME)
    # cur = conn_django.cursor()
    # cur.execute('''
    #     TRUNCATE TABLE %s;
    # ''' % TABLE_NAME)
    # cur.close()

    # Replace with new data
    print('Inserting retrieved data...')
    engine_backend = create_engine(DJANGO_DB_PATH)
    df.to_sql(TABLE_NAME, engine_backend, if_exists='replace')

    # conn_django.close()
    print("...Django connection closed.")

except Exception as e:
    print("Django DB connection failed: {}".format(e))


