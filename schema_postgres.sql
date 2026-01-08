-- PostgreSQL schema for Prompten AI Novel Generator
-- Compatible with PostgreSQL 12+

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector"; -- pgvector extension for vector operations

-- Presets table
CREATE TABLE presets (
    preset_id VARCHAR(255) PRIMARY KEY,
    description TEXT NOT NULL,
    include_doc_types JSONB, -- PostgreSQL JSONB for better querying
    include_scene_types JSONB,
    chapter_no_min INTEGER,
    chapter_no_max INTEGER,
    exclude_nc BOOLEAN DEFAULT true
);

-- Corpora table
CREATE TABLE corpora (
    corpus_id VARCHAR(255) PRIMARY KEY,
    folder_path TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Corpus chunks table with vector embeddings
CREATE TABLE corpus_chunks (
    chunk_id SERIAL PRIMARY KEY,
    corpus_id VARCHAR(255) NOT NULL,
    text TEXT NOT NULL,
    source_path TEXT NOT NULL,
    doc_type VARCHAR(50) NOT NULL,
    scene_type VARCHAR(50) NOT NULL,
    chapter_no INTEGER,
    rating_hint VARCHAR(255) NOT NULL,
    embedding VECTOR(1536), -- OpenAI ada-002 dimension, adjust as needed
    embedding_model VARCHAR(100) DEFAULT 'text-embedding-ada-002',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (corpus_id) REFERENCES corpora(corpus_id) ON DELETE CASCADE
);

-- Projects table
CREATE TABLE projects (
    project_id VARCHAR(255) PRIMARY KEY,
    corpus_id VARCHAR(255) NOT NULL,
    preset_id VARCHAR(255) NOT NULL,
    title TEXT NOT NULL,
    prompt TEXT,
    chapter_count INTEGER NOT NULL CHECK (chapter_count > 0),
    style_profile JSONB, -- JSONB for complex style profiles
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (corpus_id) REFERENCES corpora(corpus_id),
    FOREIGN KEY (preset_id) REFERENCES presets(preset_id)
);

-- Chapters table
CREATE TABLE chapters (
    chapter_id SERIAL PRIMARY KEY,
    project_id VARCHAR(255) NOT NULL,
    order_num INTEGER NOT NULL CHECK (order_num > 0),
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    generated BOOLEAN DEFAULT false,
    content TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
    UNIQUE(project_id, order_num)
);

-- Indexes for better performance
CREATE INDEX idx_corpus_chunks_corpus_id ON corpus_chunks(corpus_id);
CREATE INDEX idx_chapters_project_id ON chapters(project_id);
CREATE INDEX idx_projects_corpus_id ON projects(corpus_id);
CREATE INDEX idx_projects_preset_id ON projects(preset_id);
CREATE INDEX idx_chapters_order ON chapters(project_id, order_num);

-- Vector search indexes (pgvector)
CREATE INDEX idx_corpus_chunks_embedding ON corpus_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
CREATE INDEX idx_corpus_chunks_embedding_hnsw ON corpus_chunks USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);

-- Indexes for JSONB fields (PostgreSQL specific)
CREATE INDEX idx_presets_doc_types ON presets USING GIN (include_doc_types);
CREATE INDEX idx_presets_scene_types ON presets USING GIN (include_scene_types);
CREATE INDEX idx_projects_style_profile ON projects USING GIN (style_profile);

-- Optional: Add a function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_chapters_updated_at BEFORE UPDATE ON chapters
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Vector search functions
CREATE OR REPLACE FUNCTION find_similar_chunks(
    query_embedding VECTOR(1536),
    corpus_id_filter VARCHAR(255) DEFAULT NULL,
    doc_type_filter VARCHAR(50) DEFAULT NULL,
    scene_type_filter VARCHAR(50) DEFAULT NULL,
    limit_count INTEGER DEFAULT 10,
    similarity_threshold FLOAT DEFAULT 0.7
)
RETURNS TABLE(
    chunk_id INTEGER,
    corpus_id VARCHAR(255),
    text TEXT,
    source_path TEXT,
    doc_type VARCHAR(50),
    scene_type VARCHAR(50),
    chapter_no INTEGER,
    rating_hint VARCHAR(255),
    similarity_score FLOAT
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        cc.chunk_id,
        cc.corpus_id,
        cc.text,
        cc.source_path,
        cc.doc_type,
        cc.scene_type,
        cc.chapter_no,
        cc.rating_hint,
        1 - (cc.embedding <=> query_embedding) as similarity_score
    FROM corpus_chunks cc
    WHERE (corpus_id_filter IS NULL OR cc.corpus_id = corpus_id_filter)
      AND (doc_type_filter IS NULL OR cc.doc_type = doc_type_filter)
      AND (scene_type_filter IS NULL OR cc.scene_type = scene_type_filter)
      AND cc.embedding IS NOT NULL
      AND (1 - (cc.embedding <=> query_embedding)) >= similarity_threshold
    ORDER BY cc.embedding <=> query_embedding
    LIMIT limit_count;
END;
$$;