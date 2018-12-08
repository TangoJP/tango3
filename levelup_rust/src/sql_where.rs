use std::vec::Vec;

pub enum WhereClause {
    Equality_str,
    Inequality_str,
    LargerThan_str {inclusive: bool},
    SmallerThan_str {inclusive: bool},
    Range_str {low_inclusive: bool, up_inclusive: bool},
    Equality_num,
    Inequality_num,
    LargerThan_num {inclusive: bool},
    SmallerThan_num {inclusive: bool},
    Range_num {low_inclusive: bool, up_inclusive: bool},
}