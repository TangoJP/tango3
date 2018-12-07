extern crate postgres;

use postgres::{Connection, TlsMode};



fn main() {
    let conn = match Connection::connect(
        "postgresql+psycopg2://postgres:postgres@127.0.0.1/levelup_abstracts1",
        TlsMode::None
    ) {
        Ok(conn) => {
            println!("Connection successfully made.");
            conn
        },
        Err(e) => {
            println!("Connection error: {}", e);
            return;
        }
    };
    
    let statement1 = conn.prepare(
        "SELECT word_id, lemmatized_word, pos_tag FROM words ORDER BY 1 LIMIT 5"
    ).unwrap();

    let statement2 = conn.prepare(
        "SELECT COUNT(*) FROM words"
    ).unwrap();

    for row in &statement1.query(&[]).unwrap() {
            let word_id: i32 = row.get(0);
            let lemmatized_word: String = row.get(1);
            let pos_tag: String = row.get(2);
            println!("{:?}\t{:?}\t{:?}", word_id, lemmatized_word, pos_tag);

    }
    let res = &statement2.query(&[]).unwrap();
    let count: i64 = res.get(0).get(0);         //For postgres Int8, use Rust i64 for conversion. Otherwise FromSql trait won't work
    println!("{:?}", count)
}