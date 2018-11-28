CREATE TABLE sentences (
    sentence_id SERIAL,
    document_id INTEGER,
    in_doc_sentence_index INTEGER,
    raw_text TEXT,
    word_ids VARCHAR(10) [],
    pos_structure TEXT,
    pos_structure_tags VARCHAR(10) [],
    relative_pronouns VARCHAR(10) [],
    tense VARCHAR(30),
    difficulty FLOAT(3),
    PRIMARY KEY (document_id, in_doc_sentence_index),
    FOREIGN KEY (document_id) REFERENCES documents(document_id)
);

/* or use boolean columns for SV, SVOC, when, where etc for pos_tags
and relative pronouns*/