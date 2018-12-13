import unittest
import pandas as pd
import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from levelup.scripts.sql.table_querier import DocumentsTableRetriever

class TestDocumentsTableRetriever(unittest.TestCase):

    def setUp(self):
        self.retriever = DocumentsTableRetriever(
            table_name="documents",
            column_selection=["document_id", "num_characters"],
            order_by=["document_id", "num_characters"],
            descending=True,
            num_rows=10,
            title_like="research",
            source_like="new york",
            category="cooking",
            num_words_min=1,
            num_words_max=500,
            date_added_after=None,
            date_added_before=None,
            date_updated_after=None,
            date_updated_before=None
        )
        self.retriever2 = DocumentsTableRetriever(
            table_name="documents",
            column_selection=["document_id", "num_words", "title", "date_added"],#, "num_characters"],
            order_by=["num_words"],
            descending=True,
            num_rows=20,
        )

    def test_create_sql_statement(self):
        self.retriever.create_sql_statement()
        expected = "SELECT document_id, num_characters FROM documents ORDER BY document_id, num_characters DESC LIMIT 10;"
        self.assertEqual(expected, self.retriever.sql_statement)
        print("SQL: {:s}".format(self.retriever.sql_statement))

    def test_retrieve_table(self):
        engine = create_engine('postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_abstracts1')
        conn = engine.connect()

        self.retriever2.create_sql_statement()
        print("SQL stmt2: ", self.retriever2.sql_statement)

        df = self.retriever2.retrieve_table(conn)
        
        print(df.head(50))


if __name__ == "__main__":
    unittest.main()