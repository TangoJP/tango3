from sqlalchemy import create_engine
import psycopg2

engine = create_engine('postgresql+psycopg2://benkyo:study@127.0.0.1/levelup')
try:
    connection = engine.connect()
    print("Connected!")
    connection.close()
except Exception as e:
    print("Failed!")
    raise ConnectionError("{}".format(e))

class WordMetricsORM:
    pass