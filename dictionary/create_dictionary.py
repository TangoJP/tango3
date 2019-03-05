#
# This code loads sqlite version of the public domain English-Japanese dictionary
# and inserts all the entries into a PostgreSQL database that is part of the
# tango3 application.
#
# Below is the original Copyright notice from http://kujirahand.com/
#
# ############################################################################
# The MIT License (MIT)
# Copyright (c) 2016 kujirahand
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# ############################################################################
#
# 
# * Crude, one-time code implemented below
# 

import sqlite3
import psycopg2

DB_SQL3 = 'dictionary/ejdict.sqlite3'
DB_POSTGRES = {
    'host': 'localhost',
    'database': 'dictionary',
    'user': 'postgres',
    'password': 'postgres'
}

# Connect to sqlite3
try:
    conn_sql3 = sqlite3.connect(DB_SQL3)
    cursor_sql3 = conn_sql3.cursor()
    print("SQLite3 connection made...")
except Exception as e:
    print("SQLite3 connection failed: {}".format(e))

# Fetch data from sqlite3
try:
    sql_fetch = '''
        SELECT * 
        FROM items
        ORDER BY item_id;
    '''
    cursor_sql3.execute(sql_fetch)

    rows_sql3 = cursor_sql3.fetchall()
    # for row in rows_sql3[:50]:
    #     print(row)
    print("Fetching failed succeeded...")
except Exception as e:
    print("Fetching failed: {}".format(e))

# Connect to postgres
try:
    conn_postgres = psycopg2.connect(**DB_POSTGRES)
    cursor_postgres = conn_postgres.cursor()
    print("Postgres connection made...")
except:
    print("Postgres connection failed: {}".format(e))

# Insert into postgres
try:
    sql_insert = '''
        INSERT INTO items (item_id, word, meaning, difficulty) VALUES (%s, %s, %s, %s)
    '''
    for i, row in enumerate(rows_sql3):
        cursor_postgres.execute(sql_insert, row)
        print("Inserting item #{}".format(i+1))
    print("...Insertion complete.")

except:
    print("Insertion failed: {}".format(e))

# Close connections
if conn_sql3:
    conn_sql3.close()
    
if conn_postgres:
    conn_postgres.commit()
    conn_postgres.close()