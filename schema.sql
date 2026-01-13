-- Database schema for Prompten AI Novel Generator
-- Using SQLite as the database (can be adapted for PostgreSQL/MySQL)

-- Presets table
CREATE TABLE presets (
    preset_id TEXT PRIMARY KEY,
    description TEXT NOT NULL,
    include_doc_types TEXT, -- JSON array
    include_scene_types TEXT, -- JSON array
    chapter_no_min INTEGER,
    chapter_no_max INTEGER,
    exclude_nc BOOLEAN DEFAULT 1
);

-- Corpora table
CREATE TABLE corpora (
    corpus_id TEXT PRIMARY KEY,
    folder_path TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Corpus chunks table
CREATE TABLE corpus_chunks (
    chunk_id INTEGER PRIMARY KEY AUTOINCREMENT,
    corpus_id TEXT NOT NULL,
    text TEXT NOT NULL,
    source_path TEXT NOT NULL,
    doc_type TEXT NOT NULL,
    scene_type TEXT NOT NULL,
    chapter_no INTEGER,
    rating_hint TEXT NOT NULL,
    FOREIGN KEY (corpus_id) REFERENCES corpora(corpus_id) ON DELETE CASCADE
);

-- Projects table
CREATE TABLE projects (
    project_id TEXT PRIMARY KEY,
    corpus_id TEXT NOT NULL,
    preset_id TEXT NOT NULL,
    title TEXT NOT NULL,
    prompt TEXT,
    chapter_count INTEGER NOT NULL,
    style_profile TEXT, -- JSON object
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (corpus_id) REFERENCES corpora(corpus_id),
    FOREIGN KEY (preset_id) REFERENCES presets(preset_id)
);

-- Chapters table
CREATE TABLE chapters (
    chapter_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id TEXT NOT NULL,
    order_num INTEGER NOT NULL, -- 'order' is a reserved word
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    generated BOOLEAN DEFAULT 0,
    content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
    UNIQUE(project_id, order_num)
);


-- World Settings table
CREATE TABLE world_settings (
    world_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    description TEXT NOT NULL,
    rules TEXT, -- JSON array of rules
    cultural_notes TEXT,
    geography TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

-- Character Profiles table
CREATE TABLE character_profiles (
    character_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    description TEXT NOT NULL,
    personality TEXT,
    backstory TEXT,
    relationships TEXT, -- JSON
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

-- Writing Rules table
CREATE TABLE writing_rules (
    rule_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT, -- e.g., "Style", "Plot", "Character"
    severity TEXT, -- "Strict", "Guideline"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

-- Indexes for better performance
CREATE INDEX idx_corpus_chunks_corpus_id ON corpus_chunks(corpus_id);
CREATE INDEX idx_chapters_project_id ON chapters(project_id);
CREATE INDEX idx_projects_corpus_id ON projects(corpus_id);
CREATE INDEX idx_projects_preset_id ON projects(preset_id);
CREATE INDEX idx_world_settings_project_id ON world_settings(project_id);
CREATE INDEX idx_character_profiles_project_id ON character_profiles(project_id);
