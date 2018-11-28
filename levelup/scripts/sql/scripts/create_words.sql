CREATE TABLE wrods (
    word_id SERIAL PRIMARY KEY
    word VARCHAR(50),
    lemmatized_word VARCHAR(50),
    pos_tag VARCHAR(20),
    date_added TIMESTAMP
)