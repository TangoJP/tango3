CREATE TABLE wrods (
    word_id SERIAL PRIMARY KEY
    lemmatized_word VARCHAR(50),
    pos_tag VARCHAR(20),
    date_added TIMESTAMP,
    num_appearance_cumulative INTEGER,
    num_appearance_daily INTEGER,
    num_appearance_weekly INTEGER,
    num_appearance_weekly INTEGER,
    num_appearance_yearly INTEGER,
    difficulty FLOAT(3)
)