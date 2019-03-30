import json
import pandas as pd
import numpy as np
import scipy.sparse as sp
from collections import Counter
import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
# from scikit-learn import *    # Tf-Idf etc to be imported


def get_table(conn, sql):
    """
    Placeholder function for SQL query. It will be just used to get a DataFrame
    obj that is a result of a query.
    """
    # sql = "\
    # SELECT document_id, title, word_counter\
    # FROM documents\
    # ORDER BY 1;"

    df = pd.read_sql(sql, conn)

    return df

def get_countvector(list_of_counters):
    """
    Convert a list of counters to a countvector. Each element is a dictionary
    (or Counter obj) whose keys are word_ids and the values the counts for the
    IDs.
    """
    if type(list_of_counters) != pd.Series and type(list_of_counters) != list:
        raise ValueError("list_of_counters must be a list or pd.Series")
    if type(list_of_counters) == pd.Series:
        list_of_counters = list(list_of_counters)

    unique_keys = set([
        int(key)
        for counter in list_of_counters
        for key in counter.keys()])
    unique_keys = sorted(list(unique_keys))

    num_rows = len(list_of_counters)
    num_cols = len(unique_keys)

    matrix = np.zeros((num_rows, num_cols))

    for i, counter in enumerate(list_of_counters):
        for k, v in counter.items():
            matrix[i, int(k)] = v

    return matrix


def get_document_frequency(countvector):
    # X = check_array(countvector, accept_sparse=('csr', 'csc'))
    if not sp.issparse(countvector):
        X = sp.csr_matrix(countvector)
    else:
        X = countvector
    
    # Below is borrowed from sklearn.feature_extraction.text.py
    # https://github.com/scikit-learn/scikit-learn/blob/master/sklearn/feature_extraction/text.py
    if sp.isspmatrix_csr(X):
        return np.bincount(X.indices, minlength=X.shape[1])
    else:
        return np.diff(X.indptr)

def get_tfidf(countvector):
    pass

def get_most_frequent_word_ids(list_of_counters, head=None):
    counter_sum = Counter()
    for counter in list_of_counters:
        counter_sum += Counter(counter)
    
    df = pd.DataFrame.from_dict(counter_sum, orient='index')
    top = list(df.sort_values(0, ascending=False).index)
    if head:
        top = top[:head]
    return df

def get_most_frequent_word_ids_by_category():
    """
    Function to get most frequently used word_ids by category.
    """
    pass

def get_most_frequent_word_ids_by_source():
    """
    Function to get most frequently used word_ids by source.
    """
    pass

def get_most_frequent_word_ids_by_date():
    """
    Function to get most frequently used word_ids by date range (e.g weekly, monthly, etc).
    """
    pass


if __name__ == "__main__":
    engine = create_engine('postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_test_bbc')
    conn = engine.connect()

    sql = "\
        SELECT document_id, title, word_counter\
        FROM documents\
        ORDER BY 1;"

    df = get_table(conn, sql)
    mat = get_countvector(df['word_counter'])

    print(mat)


    top = get_most_frequent_word_ids(list(df['word_counter']), head=20)
    # top = list(series.sort_values(0, ascending=False).index)[:50]
    # top = [int(i) for i in top]
    # print(series.sort_values(0, ascending=False))

    print(top[0])
    print(top.describe())
    
    # import matplotlib.pyplot as plt
    # top[0].plot(kind='hist', bins=1000)
    # plt.xlim([0, 200])
    # plt.ylim([0, 1000])
    # plt.show()

    dfreq = get_document_frequency(mat)
    print(mat.shape)
    print(dfreq.shape)
    # print(dfreq.todense())

    dfreq_df = pd.Series(dfreq).reset_index()
    dfreq_df.rename(columns={'index':'word_id', 0: 'count'}, inplace=True)

    with open('levelup/tests/test_data/mapper_vocab_bbc.json', 'r') as infile:
        mapper = json.load(infile)
    mapper_r = {v:k for k, v in mapper.items()}
    dfreq_df['lemmatized'] = dfreq_df['word_id'].map(mapper_r)
    dfreq_df = dfreq_df.sort_values('count', ascending=False)
    print(dfreq_df.sort_values('count', ascending=False))

    dfreq_df.to_csv('levelup/scripts/scratches/vectorizer_test1.csv', index=False)