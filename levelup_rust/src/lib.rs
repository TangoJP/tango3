extern crate postgres;
extern crate chrono;

pub mod sql;

use std::vec::Vec;
use postgres::{Connection, TlsMode};
use postgres::rows::Rows;
// use sql;
// use chrono::{DateTime, Local, TimeZone};
// use std::io;
// use std::fmt;

pub struct WordsSelector<'a> {//<Tz: TimeZone> {
    select_columns: Vec<&'a str>,
    from: String,
    pos_tag: String,
    ent_type: String,
    exclude_stop: bool,
    // difficulty: f64,
    //last_appearance: DateTime<Tz>,
    row_limit: Option<i32>,
}

impl<'a> WordsSelector<'a> {
    pub fn new(
            select_columns: Vec<&'a str>,
            pos_tag: &str, 
            ent_type: &str, 
            exclude_stop: bool,
            row_limit: Option<i32>
        ) -> WordsSelector<'a> {

            WordsSelector {
                select_columns: select_columns,
                from: "words".to_string(),
                pos_tag: pos_tag.to_string(),
                ent_type: ent_type.to_string(),
                exclude_stop:exclude_stop,
                // difficulty: difficulty,
                row_limit: row_limit,
            }

        }

    fn _select_statement(&self) -> String {
        let mut base_stmt = "SELECT ".to_string();
        let num_columns = self.select_columns.len();
        for (i, column) in self.select_columns.iter().enumerate() {
            base_stmt.push_str(column);
            // append ", " if the column is not the last one selected
            if i != num_columns - 1 {
                base_stmt.push_str(", ");
            }
        }
        base_stmt
    }

    fn _from_statement(&self) -> String {
        let mut base_stmt = "FROM ".to_string();
        base_stmt.push_str(&self.from);
        base_stmt
    }

    fn _where_statement(&self) -> String {

        let mut stmt = "".to_string();

        if &self.pos_tag != "" {
            stmt.push_str("pos_tag=\'");
            stmt.push_str(&self.pos_tag);
            stmt.push_str("\'");
        } else {}

        if (stmt != "") && (&self.ent_type != "") {
            stmt.push_str(" AND ent_type=\'");
            stmt.push_str(&self.ent_type);
            stmt.push_str("\'");
        } else if (stmt == "") && (&self.ent_type != "") {
            stmt.push_str("ent_type=\'");
            stmt.push_str(&self.ent_type);
            stmt.push_str("\'");
        } else {}

        if (stmt != "") && (self.exclude_stop) {
            stmt.push_str(" AND NOT is_stop");
        } else if (stmt == "") && (self.exclude_stop) {
            stmt.push_str("NOT is_stop");
        } else {}

        if stmt != "" {
            let mut where_stmt = "WHERE ".to_string();
            where_stmt.push_str(&stmt);
            where_stmt
        } else {
            stmt
        }
    }

    fn _limit_statement(&self) -> String {
        let mut stmt = "LIMIT ".to_string();

        if let Some(i) = self.row_limit {
            stmt.push_str(&(i.to_string()));
            stmt
        } else { "".to_string() }
    }

    pub fn create_statement(&self) -> String {
        let mut base_stmt = self._select_statement();
        let from_stmt = self._from_statement();
        let where_stmt = self._where_statement();
        let limit_stmt = self._limit_statement();
        
        base_stmt.push_str(" ");
        base_stmt.push_str(&from_stmt);         // Add FROM stmt
        if where_stmt != "" {                   // Add WHERE stmt
            base_stmt.push_str(" ");
            base_stmt.push_str(&where_stmt);
        } else {}
        if limit_stmt != "" {                   // Add WHERE stmt
            base_stmt.push_str(" ");
            base_stmt.push_str(&limit_stmt);
        } else {}
        
        base_stmt.push_str(";");
        base_stmt
    }

    pub fn query(&self, conn: Connection) -> Result<Rows, postgres::Error> {
        let stmt = self.create_statement();
        println!("SQL statement:\n\"{}\"", stmt);

        let command = conn.prepare(&stmt).unwrap();
        let rows = command.query(&[]);
        rows
    }

}


fn select_from_words_database(
        conn: Connection, 
        selector: WordsSelector) -> Result<Rows, postgres::Error> {
    let stmt = selector.create_statement();

    println!("SQL statement:\n\"{}\"", stmt);

    let command = conn.prepare(&stmt).unwrap();
    let rows = command.query(&[]);
    rows
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_word_selector() {
        println!("========== Testing Statement Creation on WordsSelector ==========");

        let selection1 = vec!["word_id", "lemmatized_word", "pos_tag", "ent_type"];
        let selector1 = WordsSelector::new(selection1.clone(), "NN", "", true, Some(5));
        println!("pos_tag: {:?}", selector1.pos_tag);
        println!("ent_type: {:?}", selector1.ent_type);
        println!("exclude_stop: {:?}", selector1.exclude_stop);

        let stmt1 = selector1.create_statement();
        println!("Limit to 5 rows");
        println!("{}", &stmt1);
        println!("\n");

        let selection2 = vec!["word_id", "pos_tag", "ent_type"];
        let selector2 = WordsSelector::new(selection2.clone(), "VB", "ORG", false, None);
        println!("pos_tag: {:?}", selector2.pos_tag);
        println!("ent_type: {:?}", selector2.ent_type);
        println!("exclude_stop: {:?}", selector2.exclude_stop);

        let stmt2 = selector2.create_statement();
        println!("No limit to # rows");
        println!("{}", &stmt2);
        println!("\n");
    }

    #[test]
    fn test_query_with_selector(){
        println!("========== Testing Statement Full Words Selection ==========");

        let selection = vec!["word_id", "lemmatized_word", "pos_tag, ent_type"];
        let selector = WordsSelector::new(selection.clone(), "NN", "CARDINAL", true, Some(50));
        

        println!("pos_tag: {:?}", selector.pos_tag);
        println!("ent_type: {:?}", selector.ent_type);
        println!("exclude_stop: {:?}", selector.exclude_stop);

        let conn = match Connection::connect(
            "postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_abstracts1",
            TlsMode::None) {
            Ok(conn) => {
                println!("Connection successfully made.");
                conn
            },
            Err(e) => {
                println!("Connection error: {}", e);
                return;
            }
        };

        let rows = select_from_words_database(conn, selector).unwrap();

        println!("word_id | lemmatized_word | pos_tag | ent_type ");
        println!("------------------------------------");
        for row in rows.iter() {
            let word_id: i32 = row.get(0);
            let lemmatized_word: String = row.get(1);
            let pos_tag: String = row.get(2);
            let ent_type: String = row.get(3);
            println!("| {}\t| {}\t| {}\t| {}\t|", word_id, lemmatized_word, pos_tag, ent_type);
        }
    }
}


