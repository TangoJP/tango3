import pandas as pd
import psycopg2
import sqlalchemy
from sqlalchemy import create_engine, inspect

# BACKEND_DB_PATH = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_test_run'
# DICT_DB_PATH = 'postgresql+psycopg2://postgres:postgres@127.0.0.1/dictionary'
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

# engine_backend = create_engine(BACKEND_DB_PATH)
# engine_dict = create_engine(DICT_DB_PATH)

# query_words2retrieve = '''
#     SELECT word
#     FROM items
#     WHERE word_id IS NULL;
# '''

# df_word_list = pd.read_sql(query_words2retrieve, engine_dict)
# df_word_list.drop_duplicates(inplace=True)
# check_list = sorted(list(df_word_list['word']))

# # print(check_list)
# print("# of words without word_id: {}".format(len(check_list)))

try:
    conn_dict = psycopg2.connect(**DICT_DB)
    conn_backend = psycopg2.connect(**BACKEND_DB)
    
    cursor_dict = conn_dict.cursor()
    cursor_backend = conn_backend.cursor()
    
    query_words2retrieve = '''
        SELECT word
        FROM jisho
        WHERE word_id IS NULL;
    '''
    cursor_dict.execute(query_words2retrieve)
    rows_words2check = cursor_dict.fetchall()
    check_list = [row[0] for row in rows_words2check]
    print("# of words without word_id: {}".format(len(check_list)))

    query_get_word_id = '''
        SELECT word_id
        FROM words
        WHERE lemmatized_word = %s;
    '''

    query_insert_word_id = '''
        UPDATE jisho
        SET word_id = %s
        WHERE word = %s;
    '''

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


