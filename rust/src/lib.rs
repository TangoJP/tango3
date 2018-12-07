extern crate postgres;
extern crate chrono;

use postgres::{Connection, TlsMode};
use postgres::rows::Rows;
// use chrono::{DateTime, Local, TimeZone};
// use std::io;
// use std::fmt;

pub struct word_selector {//<Tz: TimeZone> {
    pos_tag: String,
    ent_type: String,
    is_stop: bool,
    difficulty: f64,
    //last_appearance: DateTime<Tz>,
}

impl word_selector {
    fn new() {}
}


fn select_by_pos_tag(conn: Connection, pos_tag: &str) -> Result<Rows, postgres::Error> {
    let mut statement = String::from("SELECT * FROM words WHERE pos_tag=\'");
    statement.push_str(pos_tag);
    statement.push_str("\'");
    println!("{}", statement);

    let command = conn.prepare(&statement).unwrap();
    let rows = command.query(&[]);
    rows
}


#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_works() {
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
            // let pos_tag: String = row.get(2);
            // println!("{:?}\t{:?}\t{:?}", word_id, lemmatized_word, pos_tag);
            println!("{:?}\t{:?}", word_id, lemmatized_word);
        }
    }
}
