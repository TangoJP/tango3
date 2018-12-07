extern crate postgres;


use postgres::{Connection, TlsMode};
use postgres::rows::Rows;
use std::io;
use std::fmt;

    
fn select_by_pos_tag(conn: Connection, pos_tag: &str) -> Rows {
    let statement = String::from("SELECT * FROM words WHERE post_tag=");
    statement.push_str(pos_tag);

    let command = conn.prepare(&statement).unwrap();
    let rows = &command.query(&[]).unwrap() {
        Ok => rows.
        Err => {
            println!("Connection error: {}", e);
            return;
        }
    };
    
}

#[cfg(test)]
mod tests {
    #[test]
    fn it_works() {
        assert_eq!(2 + 2, 4);
    }
}
