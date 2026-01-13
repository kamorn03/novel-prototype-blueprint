-- PostgreSQL schema for Prompten AI Novel Generator
-- Compatible with PostgreSQL 12+

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
-- CREATE EXTENSION IF NOT EXISTS "vector"; -- pgvector extension (disabled for compatibility)

-- Drop tables if they exist to allow re-initialization
DROP TABLE IF EXISTS chapters CASCADE;
DROP TABLE IF EXISTS character_profiles CASCADE;
DROP TABLE IF EXISTS world_settings CASCADE;
DROP TABLE IF EXISTS writing_rules CASCADE;
DROP TABLE IF EXISTS projects CASCADE;
DROP TABLE IF EXISTS corpus_chunks CASCADE;
DROP TABLE IF EXISTS corpora CASCADE;
DROP TABLE IF EXISTS presets CASCADE;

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
    embedding FLOAT8[], -- Changed from VECTOR(1536) to standard array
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
    chapter_count INTEGER NOT NULL DEFAULT 0, -- Removed check > 0 to allow empty projects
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

-- World Settings table
CREATE TABLE world_settings (
    world_id VARCHAR(255) PRIMARY KEY,
    project_id VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    rules JSONB, -- JSON array of rules
    cultural_notes TEXT,
    geography TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

-- Character Profiles table
CREATE TABLE character_profiles (
    character_id VARCHAR(255) PRIMARY KEY,
    project_id VARCHAR(255) NOT NULL,
    name TEXT NOT NULL,
    role VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    personality TEXT,
    backstory TEXT,
    relationships JSONB, -- JSON object
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

-- Writing Rules table
CREATE TABLE writing_rules (
    rule_id VARCHAR(255) PRIMARY KEY,
    project_id VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50), -- e.g., "Style", "Plot", "Character"
    severity VARCHAR(20), -- "Strict", "Guideline"
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

-- Indexes for better performance
CREATE INDEX idx_corpus_chunks_corpus_id ON corpus_chunks(corpus_id);
CREATE INDEX idx_chapters_project_id ON chapters(project_id);
CREATE INDEX idx_projects_corpus_id ON projects(corpus_id);
CREATE INDEX idx_projects_preset_id ON projects(preset_id);
CREATE INDEX idx_chapters_order ON chapters(project_id, order_num);
CREATE INDEX idx_world_settings_project_id ON world_settings(project_id);
CREATE INDEX idx_character_profiles_project_id ON character_profiles(project_id);
CREATE INDEX idx_writing_rules_project_id ON writing_rules(project_id);

-- Vector search indexes (pgvector)
-- CREATE INDEX idx_corpus_chunks_embedding ON corpus_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
-- CREATE INDEX idx_corpus_chunks_embedding_hnsw ON corpus_chunks USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);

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
    query_embedding FLOAT8[], -- Changed from VECTOR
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
    -- Fallback: Return chunks without similarity calculation (or linear scan if implemented)
    -- Since pgvector operators like <=> won't work, we just return matching chunks physically.
    -- TODO: Implement cosine similarity for arrays if needed.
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
        0.0::float as similarity_score -- Dummy score
    FROM corpus_chunks cc
    WHERE (corpus_id_filter IS NULL OR cc.corpus_id = corpus_id_filter)
      AND (doc_type_filter IS NULL OR cc.doc_type = doc_type_filter)
      AND (scene_type_filter IS NULL OR cc.scene_type = scene_type_filter)
    LIMIT limit_count;
END;
$$;