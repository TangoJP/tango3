import pandas as pd
import psycopg2
import sqlalchemy
from sqlalchemy import create_engine, inspect

# Database conifgurations
BACKEND_DB = {
    'host': 'localhost',
    'database': 'levelup_test_run',
    'user': 'postgres',
    'password': 'postgres'
}

DICT_DB = {
    'host': 'localhost',
    'database': 'dictionary',
    'user': 'postgres',
    'password': 'postgres'
}

try:
    # Connect to DBs and create cursors
    conn_dict = psycopg2.connect(**DICT_DB)
    conn_backend = psycopg2.connect(**BACKEND_DB)
    
    cursor_dict = conn_dict.cursor()
    cursor_backend = conn_backend.cursor()
    
    # Create a list of words to check
    query_words2retrieve = '''
        SELECT word
        FROM jisho
        WHERE word_id IS NULL;
    '''
    cursor_dict.execute(query_words2retrieve)
    rows_words2check = cursor_dict.fetchall()
    check_list = [row[0] for row in rows_words2check]
    print("# of words without word_id: {}".format(len(check_list)))

    # query for getting word_id from backend DB
    query_get_word_id = '''
        SELECT word_id
        FROM words
        WHERE lemmatized_word = %s;
    '''

    # query for inserting word_id to the dictionary DB/table
    query_insert_word_id = '''
        UPDATE jisho
        SET word_id = %s
        WHERE word = %s;
    '''

    # Iterate over the check_list and insert word_id
    for w in check_list:
        try:
            cursor_backend.execute(query_get_word_id, (w,))
            res = cursor_backend.fetchone()
            if res:
                print("Inserting for {}: {}".format(w, res[0]))
                cursor_dict.execute(query_insert_word_id, (res[0], w))
                conn_dict.commit()
        except:
            continue

    # conn_dict.commit()

except:
    print("...Insertion Session failed.")

finally:
    conn_backend.close()
    conn_dict.close()


