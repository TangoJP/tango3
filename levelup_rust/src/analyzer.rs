extern crate postgres;
extern crate counter;

use postgres::Connection;
use std::vec::Vec;
use std::collections::HashMap;
use counter::Counter;

/// Retrieve a HashMap that contains word_ids as keys and their # of appearances
/// as values (i.e. {word_id: count})
/// 
pub fn retrieve_document_counts(conn: &Connection, document_id: i32) -> HashMap<i32, usize> {

    let mut stmt = "\
        SELECT document_id, word_ids \
        FROM sentences \
        WHERE document_id=".to_string();
    stmt.push_str(&document_id.to_string());
    stmt.push_str(";");

    let command = conn.prepare(&stmt).unwrap();

    let mut total_counts = <Counter<i32>>::new();
    for row in &command.query(&[]).unwrap() {
        // let document_id: i32 = row.get(0);
        let word_ids: Vec<i32> = row.get(1);
        let id_counts = word_ids
            .iter()
            .map(|x| *x)
            .collect::<Counter<i32>>();
        total_counts = total_counts + id_counts;
    }
    let total_counts_map = total_counts.into_map();
    total_counts_map
}