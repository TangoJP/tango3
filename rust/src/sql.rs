// extern crate postgres;
// extern crate chrono;

use std::vec::Vec;
// use std::string::ToString;

enum Select<'a> {
    All,
    Columns {columns: Vec<&'a str>},
}

fn select_all_statement() -> String {
    "SELECT *".to_string()
}

pub fn select_statement<'a>(select_columns: Vec<&'a str>) -> String {
    let mut stmt = "SELECT ".to_string();
    let num_columns = select_columns.len();
    for (i, column) in select_columns.iter().enumerate() {
        stmt.push_str(column);
        // append ", " if the column is not the last one selected
        if i != num_columns - 1 {
            stmt.push_str(", ");
        }
    }
    stmt
}

pub fn from_statement(from: &str) -> String {
    let mut stmt = "FROM ".to_string();
    stmt.push_str(from);
    stmt
}

fn where_clause_in() {}

fn where_clause_equality<T: PartialEq + ToString>(column: &str, value: T) -> String {
    let mut stmt = column.to_string();
    stmt.push_str("=");
    stmt.push_str(&(value.to_string()));
    stmt
}

fn where_clause_inequality<T: PartialEq>(column: &str, value: T) {}

fn where_clause_larger_than<T: PartialOrd>(column: &str, value: T, inclusive: bool) {}

fn where_clause_smaller_than<T: PartialOrd>(column: &str, value: T, inclusive: bool) {}

fn where_clause_true() {}

fn where_clause_not_true() {}

fn where_clause_range() {}

fn where_statement(clauses: Vec<String>) {}

fn orderby_statement<T: PartialEq + ToString>(select_columns: Vec<T>, orderby: Vec<T>, desc: bool) -> String {
    if orderby.iter().any(|col| !select_columns.contains(&col)) {
        println!("Selected ORDER BY columns are not all in the selected columns");
        let stmt = "".to_string();
        stmt
    } else {
        let mut stmt = "ORDER BY ".to_string();
        let num_columns = select_columns.len();
        for (i, column) in select_columns.iter().enumerate() {
            stmt.push_str(&column.to_string());
            // append ", " if the column is not the last one selected
            if i != num_columns - 1 {
                stmt.push_str(", ");
            }
        }
        if desc {
            stmt.push_str(" DESC");
        } else {}
        stmt
    }
}

pub fn limit_statement(num_rows: Option<i32>) -> String {
    let mut stmt = "LIMIT ".to_string();
    if let Some(i) = num_rows {
        stmt.push_str(&(i.to_string()));
        stmt
    } else { "".to_string() }
}