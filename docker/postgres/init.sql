CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- pgvector table for STIG finding embeddings (created separately from ORM models)
CREATE TABLE IF NOT EXISTS finding_embeddings (
    id          SERIAL PRIMARY KEY,
    rule_id     TEXT NOT NULL UNIQUE,
    title       TEXT NOT NULL,
    check_text  TEXT,
    embedding   vector(1536)
);

CREATE INDEX IF NOT EXISTS finding_embeddings_vec_idx
    ON finding_embeddings USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
