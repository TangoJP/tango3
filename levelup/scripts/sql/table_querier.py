import sqlalchemy
import pandas as pd
import numpy as np

#  Streamline data retrieval and analysis
#  1. Create a SQL statement to get subset of documents for analysis using sqlalchemy module.
#  2. Query to retrive the document IDs using the SQL statement
#  3. Iterate over collected document_ID to collect & convert word_ids data in sentences DB
#  4. Step3 creates a Vec<HashMap>, whose element contains {word_id: counts}
#  5. Run CountVectorizer to create a CountVector
#  6. --- Run NLP analysis ---
#  7. Output meta-analysis data to a DB (prob via Python)


class GenericTableRetriever:
    def __init__(self,
        column_selection=[],
        table_name="",
        order_by=[],
        descending=False,
        num_rows=None):

        self.column_selection = column_selection
        self.table_name = table_name
        self.order_by = order_by
        self.descending = descending
        self.num_rows = num_rows
        self.where_clause_container = []

        self.sql_statement = None

    def _create_select_statement(self):
        if self.column_selection == []:
            stmt = "SELECT *"
        else:
            stmt = "SELECT " + ", ".join(self.column_selection)
        return stmt

    def _create_from_statement(self):
        return "FROM " + self.table_name

    def _create_where_statement(self):
        filters = [stmt for stmt in self.where_clause_container if stmt != ""]
        if filters == []:
            stmt = ""
        else:
            stmt = "WHERE " + " AND ".join(filters)

        return stmt
    
    def _create_order_by_statement(self):
        if self.order_by == []:
            stmt = ""
        else:
            stmt = "ORDER BY " + ", ".join(self.order_by)
            if self.descending:
                stmt = stmt + " DESC"
        return stmt

    def _create_limit_statement(self):
        if self.num_rows is None:
            stmt = ""
        else:
            stmt = "LIMIT " + str(self.num_rows)
        return stmt

    def create_sql_statement(self):
        stmt_select = self._create_select_statement()
        stmt_from = self._create_from_statement()
        stmt_where = self._create_where_statement()
        stmt_order_by =  self._create_order_by_statement()
        stmt_limit = self._create_limit_statement()

        stmt_sql = " ".join(
            filter(
                None, 
                [stmt_select, stmt_from, stmt_where, stmt_order_by, stmt_limit]
            )
        )
        stmt_sql = stmt_sql + ';'

        self.sql_statement = stmt_sql
        
        return

    def retrieve_table(self, conn):
        self.create_sql_statement()
        df = pd.read_sql(self.sql_statement, conn)
        
        return df


class WordsTableRetriever:
    def __init__(self,
        table_name="words",
        column_selection=["word_id"],
        order_by=[],
        descending=False,
        num_rows=None,):

        super().__init__(
            column_selection=column_selection,
            table_name=table_name,
            order_by=order_by, 
            descending=descending, 
            num_rows=num_rows)
        


class SentencesTableRetriever(GenericTableRetriever):
    def __init__(self,
        table_name="sentences",
        document_ids=[],
        column_selection=["document_id"],
        order_by=[],
        descending=False,
        num_rows=None):

        super().__init__(
            table_name=table_name,
            column_selection=column_selection, 
            order_by=order_by, 
            descending=descending, 
            num_rows=num_rows)
        self.document_ids = document_ids
    
    def _filter_by_document_ids(self):
        if self.document_ids == []:
            stmt = ""
        else:
            joined_ids = ", ".join(self.document_ids)
            stmt = "document_id IN (" + joined_ids + ")"

        self.where_clause_container.append(stmt)
        

class DocumentsTableRetriever(GenericTableRetriever):
    def __init__(self,
        table_name="documents",
        column_selection=["document_id"],
        order_by=[],
        descending=False,
        num_rows=None,
        title_like=None,
        source_like=None,
        category=None,
        num_words_min=1,
        num_words_max=None,
        date_added_after=None,
        date_added_before=None,
        date_updated_after=None,
        date_updated_before=None):

        super().__init__(
            column_selection=column_selection,
            table_name=table_name,
            order_by=order_by, 
            descending=descending, 
            num_rows=num_rows)

        self.table_name = table_name

        self.title_like = title_like
        self.source_like = source_like
        self.category = category
        self.num_words_min = num_words_min
        self.num_words_max = num_words_max
        self.date_added_after = date_added_after
        self.date_added_before = date_added_before
        self.date_updated_after = date_updated_after
        self.date_updated_before = date_updated_before

        # self.sql_statement = None

    def _fileter_by_title(self):
        stmt = "title ilike \'%" + self.title_like + "%\'" if self.title_like else ""
        self.where_clause_container.append(stmt)
    
    def _filter_by_source(self):
        stmt = "source ilike \'%" + self.source_like + "%\'" if self.source_like else ""
        self.where_clause_container.append(stmt)

    def _filter_by_category(self):
        stmt = ""
        self.where_clause_container.append(stmt)

    def _filter_by_num_words(self):
        if self.num_words_min < 1:
            self.num_words_min = 1
        if not self.num_words_max:
            stmt = "num_words >= " + str(self.num_words_min)
        if self.num_words_max:
            stmt = "num_words BETWEEN " + str(self.num_words_min) \
                    + "AND " + str(self.num_words_max)
        self.where_clause_container.append(stmt)

    def _filter_by_date_added(self):
        stmt = ""
        self.where_clause_container.append(stmt)
    
    def _filter_by_date_updated(self):
        stmt = ""
        self.where_clause_container.append(stmt)





