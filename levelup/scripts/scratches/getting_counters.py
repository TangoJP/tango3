import pandas as pd
import numpy as np
import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


engine = create_engine('postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_test_bbc')
conn = engine.connect()

sql = "\
    SELECT document_id, title, word_counter\
    FROM documents\
    ORDER BY 1;"

df = pd.read_sql(sql, conn)

conn.close()

counts = list(df.iloc[:, 2])
print(len(counts))


def get_countvector(list_of_counters):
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

mat = get_countvector(counts)

print(mat)
print(counts[0]['0'], counts[0]['1'], counts[0]['2'])
print(counts[2]['0'])
print(counts[-3]['0'], counts[-3]['1'])
print(counts[-2]['0'])
print(counts[-1]['0'], counts[-1]['1'])