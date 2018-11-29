CREATE TABLE documents (
    document_id SERIAL PRIMARY KEY,
    source VARCHAR(100),
    document_url TEXT,
    created_on TIMESTAMP NOT NULL,
    updated_on TIMESTAMP,
    published_on TIMESTAMP,
    title TEXT,
    authors TEXT [],
    categories TEXT [],
);