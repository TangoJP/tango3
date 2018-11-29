CREATE TABLE appearances (
    appearance_id SERIAL PRIMARY,
    document_id INTEGER,
    sentence_id INTEGER,
    word_id INTEGER,
    FOREIGN KEY (document_id) REFERENCES documents(document_id),
    FOREIGN KEY (sentence_id) REFERENCES sentences(sentence_id),
    FOREIGN KEY (word_id) REFERENCES words(word_id)
)