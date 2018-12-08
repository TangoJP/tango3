extern crate postgres;
extern crate chrono;

use std::vec::Vec;
use postgres::{Connection, TlsMode};
use postgres::rows::Rows;
// use chrono::{DateTime, Local, TimeZone};
// use std::io;
// use std::fmt;

pub struct WordsSelector {//<Tz: TimeZone> {
    pos_tag: String,
    ent_type: String,
    exclude_stop: bool,
    // difficulty: f64,
    //last_appearance: DateTime<Tz>,
}

impl WordsSelector {
    pub fn new(pos_tag: &str, ent_type: &str, exclude_stop: bool) -> WordsSelector {
        WordsSelector {
            pos_tag: pos_tag.to_string(),
            ent_type: ent_type.to_string(),
            exclude_stop:exclude_stop,
            // difficulty: difficulty,
        }
    }

    fn _create_select_statement(&self, selection: Vec<&str>) -> String {
        let mut base_stmt = "SELECT ".to_string();

        let num_columns = selection.len();
        for (i, word) in selection.iter().enumerate() {
            base_stmt.push_str(word);
            if i != num_columns - 1 {
                base_stmt.push_str(", ");
            }
        };
        base_stmt
    }

    fn _create_from_statement(&self, from: &str) -> String {
        let mut base_stmt = "FROM ".to_string();
        base_stmt.push_str(from);
        base_stmt
    }

    fn _create_where_statement(&self) -> String {

        let mut stmt = "".to_string();

        if &self.pos_tag != "" {
            stmt.push_str("pos_tag = \'");
            stmt.push_str(&self.pos_tag);
            stmt.push_str("\'");
        } else {}

        if (stmt != "") && (&self.ent_type != "") {
            stmt.push_str(" AND ent_type = \'");
            stmt.push_str(&self.ent_type);
            stmt.push_str("\'");
        } else if (stmt == "") && (&self.ent_type != "") {
            stmt.push_str("ent_type = \'");
            stmt.push_str(&self.ent_type);
            stmt.push_str("\'");
        } else {}

        if (stmt != "") && (self.exclude_stop) {
            stmt.push_str(" AND NOT exclude_stop");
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

    pub fn create_statement(&self, selection: Vec<&str>, from: &str) -> String {
        let mut base_stmt = self._create_select_statement(selection);
        let from_stmt = self._create_from_statement(from);
        let where_stmt = self._create_where_statement();
        
        base_stmt.push_str(" ");
        base_stmt.push_str(&from_stmt);         // Add FROM stmt
        if where_stmt != "" {                   // Add WHERE stmt
            base_stmt.push_str(" ");
            base_stmt.push_str(&where_stmt);
        } else {}
        base_stmt.push_str(";");
        base_stmt
    }
}


fn select_by_pos_tag(conn: Connection, pos_tag: &str) -> Result<Rows, postgres::Error> {
    let mut statement = String::from("SELECT * FROM words WHERE pos_tag=\'");
    statement.push_str(pos_tag);
    statement.push_str("\'");
    // println!("{}", statement);

    let command = conn.prepare(&statement).unwrap();
    let rows = command.query(&[]);
    rows
}


#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_if_it_works() {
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

        let rows = select_by_pos_tag(conn, "NN").unwrap();
        for row in rows.iter() {
            let word_id: i32 = row.get(0);
            let lemmatized_word: String = row.get(1);
            println!("{:?}\t{:?}", word_id, lemmatized_word);
        }
    }

    #[test]
    #[ignore]
    fn test_new_word_selector() {
        println!("========== Testing new() on WordsSelector ==========");

        let selector = WordsSelector::new("NN", "", false);
        println!("pos_tag: {:?}", selector.pos_tag);
        println!("ent_type: {:?}", selector.ent_type);
        println!("exclude_stop: {:?}", selector.exclude_stop);
        println!("\n");
    }

    #[test]
    #[ignore]
    fn test_create_statement1() {
        println!("========== Testing Statement Creation on WordsSelector #1 ==========");

        let selection = vec!["word_id", "lemmatized_word", "pos_tag"];
        let selector = WordsSelector::new("NN", "", true);
        let mut stmt = selector._create_select_statement(selection);
        let from_stmt = selector._create_from_statement("words");
        let where_stmt = selector._create_where_statement();

        stmt.push_str(" ");
        stmt.push_str(&from_stmt);
        if where_stmt != "" {
            stmt.push_str(" ");
            stmt.push_str(&where_stmt);
        } else {}
        stmt.push_str(";");

        println!("{}", &stmt);

    }

    #[test]
    fn test_word_selector() {
        println!("========== Testing Statement Creation on WordsSelector ==========");

        let selector = WordsSelector::new("NN", "", true);
        println!("pos_tag: {:?}", selector.pos_tag);
        println!("ent_type: {:?}", selector.ent_type);
        println!("exclude_stop: {:?}", selector.exclude_stop);
        println!("\n");

        let selection = vec!["word_id", "lemmatized_word", "pos_tag"];
        let stmt = selector.create_statement(selection, "words");

        println!("{}", &stmt);

    }
}
