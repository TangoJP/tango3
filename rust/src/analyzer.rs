// extern crate postgres;
// extern crate counter;

use std::io;
use std::vec::Vec;
use std::collections::HashMap;
use counter::Counter;
use postgres::{Connection, TlsMode};
use ndarray::{Array, Array1, Array2, Ix2};
// use ndarray::error::ShapeError;
use crate::sql;
use crate::sql_selector::WordsSelector;

// Streamline data retrieval and analysis
// 1. Create a SQL statement to get subset of documents for analysis using sql module.
// 2. Query to retrive the document IDs using the SQL statement
// 3. Iterate over collected document_ID to collect & convert word_ids data in sentences DB
// 4. Step3 creates a Vec<HashMap>, whose element contains {word_id: counts}
// 5. Run CountVectorizer to create a CountVector
// 6. --- Run NLP analysis ---
// 7. Output meta-analysis data to a DB (prob via Python)


pub fn create_sql_query(selector: WordsSelector) -> String {
    selector.create_statement()
}

pub fn get_total_vocabulary_size(conn: &Connection) -> usize {
    let command = conn.prepare(
        "SELECT COUNT(*) FROM words;"
    ).unwrap();
    let rows = command.query(&[]).unwrap();
    let vocab_size: i64 = rows.get(0).get(0);
    vocab_size as usize
}

pub fn get_document_ids(conn: &Connection, sql_stmt: String) -> Vec<i32> {
    let command = conn.prepare(&sql_stmt).unwrap();

    let mut doc_ids = Vec::new();
    for row in &command.query(&[]).unwrap() {
        // let document_id: i32 = row.get(0);
        doc_ids.push(row.get(0))
    }
    doc_ids
}

/// Retrieve a HashMap that contains word_ids as keys and their # of appearances
/// as values (i.e. {word_id: count})
/// 
pub fn one_document_to_countmap(conn: &Connection, document_id: i32) -> HashMap<i32, usize> {

    let mut stmt = "\
        SELECT word_ids \
        FROM sentences \
        WHERE document_id=".to_string();
    stmt.push_str(&document_id.to_string());
    stmt.push_str(";");

    let command = conn.prepare(&stmt).unwrap();

    let mut total_counts = <Counter<i32>>::new();
    for row in &command.query(&[]).unwrap() {
        // let document_id: i32 = row.get(0);
        let word_ids: Vec<i32> = row.get(0);
        let id_counts = word_ids
            .iter()
            .map(|x| *x)
            .collect::<Counter<i32>>();
        total_counts = total_counts + id_counts;
    }
    let total_counts_map = total_counts.into_map();
    total_counts_map
}

/// For a collection of doc_ids, collect word_id count map for each doc_id.
/// 
pub fn multiple_docs_to_countmaps(conn: &Connection, document_ids: Vec<i32>) -> Vec<HashMap<i32, usize>> {
    let countmap_vector = document_ids
        .iter()
        .map(|id_| one_document_to_countmap(conn, *id_))
        .collect::<Vec<_>>();
    countmap_vector
}

pub fn map2array1(map: HashMap<i32, usize>, size: usize) -> Array1<u32> {
    let mut vector = Array1::zeros(size);
    for (k, v) in map.iter() {
        vector[*k as usize] = *v as u32;
    }
    vector
}

pub fn map2vec(map: HashMap<i32, usize>, size: usize) -> Vec<u32> {
    let mut vector = vec![0; size];
    for (k, v) in map.iter() {
        vector[*k as usize] = *v as u32;
    }
    vector
}

/// Convert a document to a 1D countvector whose size is equal to 'size' input.
/// In most cases, the size should be the size of a vocabulary, which will be
/// calculated separately. 
pub fn one_document_to_countvector(conn: &Connection, document_id: i32, size: usize) -> Vec<u32> {
    let map = one_document_to_countmap(conn, document_id);
    let vector = map2vec(map, size);
    vector
}

pub fn one_document_to_countarray(conn: &Connection, document_id: i32, size: usize) -> Array1<u32> {
    let map = one_document_to_countmap(conn, document_id);
    let vector = map2array1(map, size);
    vector
}

/// Iterate one_document_to_countvector() over multiple document_ids and 
/// return the collection as 2D array
/// 
pub fn multiple_docs_to_countvector(conn: &Connection, document_ids: Vec<i32>, vocab_size: usize) -> Array2<u32> {
    let num_rows = document_ids.len();
    let num_cols = vocab_size;

    let collection = document_ids
        .iter()
        .map(|id_| one_document_to_countarray(conn, *id_, num_cols))
        .collect::<Vec<_>>();

    let flattened: Array1<_> = collection.into_iter().flat_map(|row| row.to_vec()).collect();

    let array2 = flattened.into_shape((num_rows, num_cols));
    array2.unwrap()

}


#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    #[ignore]
    fn test_create_sql_query() {
        let selector = WordsSelector::new(
            vec!["document_id"],
            "",
            "",
            true,
            Some(100)
        );
        let stmt = create_sql_query(selector);

        assert_eq!(
            stmt, 
            "SELECT document_id FROM words WHERE NOT is_stop LIMIT 100;".to_string());
        println!("\n===== test create_sql_query() =====\n{}", stmt);
    }

    #[test]
    fn test_get_total_vocabulary_size() {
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
        let vocab_size = get_total_vocabulary_size(&conn);
        println!("\
            \n===== test get_total_vocabulary_size() =====\n\
            Vocabulary Size = {:?}\n", 
        vocab_size);
    }   

    #[test]
    #[ignore]
    fn test_get_document_ids() {
        let stmt = "\
            SELECT document_id \
            FROM documents \
            LIMIT 10;".to_string();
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

        let doc_ids = get_document_ids(&conn, stmt);

        println!("");
        println!("\n===== test get_document_ids() =====\n{:?}", doc_ids);
    }

    #[test]
    #[ignore]
    fn test_retrieve_document_counts () {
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

        println!("\n===== Test retrieve_document_counts() =====");
        for i in 0..5 {
            let count_map = one_document_to_countmap(&conn, i);
            println!("RETRIEVING COUNTS: Doc{} = {:?}", i, count_map);
        }
    }

    #[test]
    #[ignore]
    fn test_one_document_to_countvector() {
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

        // Here the size of the vector set to 200 for convenience
        let vector = one_document_to_countvector(&conn, 1, 200);

        println!("===== Test one_document2vector() =====");
        println!("{:?}", vector);
    }

    #[test]
    fn test_multiple_documents_to_countvector() {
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

        let num_rows = 2;
        let stmt = "\
            SELECT document_id \
            FROM documents \
            LIMIT 2;".to_string();
        
        let doc_ids = get_document_ids(&conn, stmt);


        assert_eq!(doc_ids.len(), num_rows);

        let vocab_size: usize = 600;
        
        let array = multiple_docs_to_countvector(&conn, doc_ids, vocab_size);
        assert_eq!(array.clone().dim(), (num_rows, vocab_size));

        println!("===== Testing 2D array conversion ======");
        println!("{:?}", array);
    }


}

