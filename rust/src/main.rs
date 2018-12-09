// extern crate postgres;
// extern crate counter;

// pub mod analyzer;


use postgres::{Connection, TlsMode};


fn main() {
    use rust::analyzer;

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
    
    for i in 0..5 {
        let count_map = analyzer::retrieve_document_counts(&conn, i);
        println!("Doc{}: {:?}", i, count_map);
    }
    
}