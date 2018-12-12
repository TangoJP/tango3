import unittest
import sqlalchemy
import pandas as pd
from levelup.scripts.sql.table_querier import DocumentsTableRetriever

class TestDocumentsTableRetriever(unittest.TestCase):

    def setUp(self):
        self.retriever = DocumentsTableRetriever(
            table_name="documents",
            column_selection=["document_id"],
            order_by=["document_id, num_characters"],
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

    def test_create_sql_statement(self):
        stmt = self.retriever.create_sql_statement()
        expected = "SELECT document_id FROM documents ORDER BY document_id, num_characters DESC LIMIT 10"
        self.assertEqual(expected, stmt)
        print("SQL: {:s}".format(stmt))


if __name__ == "__main__":
    unittest.main()