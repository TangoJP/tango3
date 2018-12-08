extern crate postgres;
extern crate counter;

use std::vec::Vec;
use std::collections::HashMap;
use postgres::Connection;
use counter::Counter;


// Streamline data retrieval and analysis
// 1. Create a SQL statement to get subset of documents for analysis using sql module.
// 2. Query to retrive the document IDs using the SQL statement
// 3. Iterate over collected document_ID to collect & convert word_ids data in sentences DB
// 4. Step3 creates a Vec<HashMap>, whose element contains {word_id: counts}
// 5. Run CountVectorizer to create a CountVector
// 6. --- Run NLP analysis ---
// 7. Output meta-analysis data to a DB (prob via Python)


pub fn create_sql_query() {}
pub fn get_document_ids() {}
pub fn collect_count_maps() {}
pub fn to_countvector() {}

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