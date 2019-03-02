import pandas as pd
import psycopg2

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

# Connect to backend database
try:
    conn_backend = psycopg2.connect(**BACKEND_DB_CONFIG)
    print("Successfully connected to Django DB...")

    df = pd.read_sql(sql_num_appr, conn_backend)

    # curr = conn_backend.cursor()
    # curr.execute(sql_num_appr)
    # res = curr.fetchone()
    print(df)

    conn_backend.close()
    print("...Connection closed.")

except Exception as e:
    print("Backend DB connection failed: {}".format(e))


# Connect to django (test) database
try:
    conn_django = psycopg2.connect(**DJANGO_DB_CONFIG)
    print("Successfully connected to Django DB...")

    conn_django.close()
    print("...Connection closed.")

except Exception as e:
    print("Django DB connection failed: {}".format(e))


