import os
import json
from typing import Dict, List, Any, Optional
from dataclasses import asdict
import psycopg2
from psycopg2.extras import RealDictCursor, execute_values
import logging

from prompten.storage import Corpus, CorpusChunk, Project, Chapter

logger = logging.getLogger(__name__)


class InMemoryStorage:
    """In-memory storage implementation for testing"""

    def __init__(self):
        self.corpora: Dict[str, Corpus] = {}
        self.projects: Dict[str, Project] = {}
        self.presets: Dict[str, Dict[str, Any]] = {}

    def save_corpus(self, corpus: Corpus) -> None:
        """Save a corpus to memory"""
        self.corpora[corpus.corpus_id] = corpus

    def get_corpus(self, corpus_id: str) -> Optional[Corpus]:
        """Retrieve a corpus from memory"""
        return self.corpora.get(corpus_id)

    def save_project(self, project: Project) -> None:
        """Save a project to memory"""
        self.projects[project.project_id] = project

    def get_project(self, project_id: str) -> Optional[Project]:
        """Retrieve a project from memory"""
        return self.projects.get(project_id)

    def save_preset(self, preset_id: str, preset_data: Dict[str, Any]) -> None:
        """Save a preset to memory"""
        self.presets[preset_id] = preset_data

    def get_preset(self, preset_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a preset from memory"""
        return self.presets.get(preset_id)

    def get_all_presets(self) -> Dict[str, Dict[str, Any]]:
        """Get all presets from memory"""
        return self.presets.copy()

    def close(self):
        """No-op for in-memory storage"""
    def close(self):
        """No-op for in-memory storage"""
        pass

    def update_chapter_content(self, project_id: str, order_num: int, content: str) -> None:
        """Update the content of a specific chapter"""
        project = self.projects.get(project_id)
        if project:
            for chapter in project.chapters:
                if chapter.order == order_num:
                    chapter.content = content
                    chapter.generated = True
    def update_chapter_content(self, project_id: str, order_num: int, content: str) -> None:
        """Update the content of a specific chapter"""
        project = self.projects.get(project_id)
        if project:
            for chapter in project.chapters:
                if chapter.order == order_num:
                    chapter.content = content
                    chapter.generated = True
                    break

    def save_world_setting(self, world: Any) -> None:
        pass # Mock

    def save_character_profile(self, char: Any) -> None:
        pass # Mock

    def save_writing_rule(self, rule: Any) -> None:
        pass # Mock

    def get_writing_rules(self, project_id: str) -> List[Any]:
        return [] # Mock


    def save_writing_rule(self, rule: Any) -> None:
        pass # Mock

    def get_writing_rules(self, project_id: str) -> List[Any]:
        return [] # Mock



logger = logging.getLogger(__name__)


class DatabaseStorage:
    """PostgreSQL-based storage implementation"""

    def __init__(self, database_url: str = None):
        self.database_url = database_url or os.getenv("DATABASE_URL")
        if not self.database_url:
            raise ValueError("DATABASE_URL environment variable is required")

        self._init_connection()

    def _init_connection(self):
        """Initialize database connection with proper settings"""
        self.conn = psycopg2.connect(self.database_url)
        self.conn.autocommit = False  # Use transactions

        # Enable vector extension if not already enabled
        # with self.conn.cursor() as cursor:
        #     cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        self.conn.commit()

    def _execute_query(self, query: str, params: tuple = None, fetch: bool = False):
        """Execute a query with error handling"""
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params or ())
                if fetch:
                    return cursor.fetchall()
                return cursor.rowcount
        except Exception as e:
            logger.error(f"Database error: {e}")
            self.conn.rollback()
            raise

    # Corpus operations
    def save_corpus(self, corpus: Corpus) -> None:
        """Save a corpus to database"""
        with self.conn.cursor() as cursor:
            # Insert corpus
            cursor.execute("""
                INSERT INTO corpora (corpus_id, folder_path)
                VALUES (%s, %s)
                ON CONFLICT (corpus_id) DO UPDATE SET
                    folder_path = EXCLUDED.folder_path
            """, (corpus.corpus_id, corpus.folder_path))

            # Insert chunks
            if corpus.chunks:
                chunk_data = []
                for chunk in corpus.chunks:
                    chunk_data.append((
                        corpus.corpus_id,
                        chunk.text,
                        chunk.source_path,
                        chunk.doc_type,
                        chunk.scene_type,
                        chunk.chapter_no,
                        chunk.rating_hint
                    ))

                execute_values(cursor, """
                    INSERT INTO corpus_chunks
                    (corpus_id, text, source_path, doc_type, scene_type, chapter_no, rating_hint)
                    VALUES %s
                    ON CONFLICT DO NOTHING
                """, chunk_data)

        self.conn.commit()
        logger.info(f"Saved corpus {corpus.corpus_id} with {len(corpus.chunks)} chunks")

    def get_corpus(self, corpus_id: str) -> Optional[Corpus]:
        """Retrieve a corpus from database"""
        # Get corpus info
        corpus_row = self._execute_query(
            "SELECT * FROM corpora WHERE corpus_id = %s",
            (corpus_id,),
            fetch=True
        )

        if not corpus_row:
            return None

        # Get chunks
        chunks_rows = self._execute_query("""
            SELECT text, source_path, doc_type, scene_type, chapter_no, rating_hint
            FROM corpus_chunks
            WHERE corpus_id = %s
            ORDER BY chunk_id
        """, (corpus_id,), fetch=True)

        chunks = []
        for row in chunks_rows:
            chunks.append(CorpusChunk(
                text=row['text'],
                source_path=row['source_path'],
                doc_type=row['doc_type'],
                scene_type=row['scene_type'],
                chapter_no=row['chapter_no'],
                rating_hint=row['rating_hint']
            ))

        return Corpus(
            corpus_id=corpus_row[0]['corpus_id'],
            folder_path=corpus_row[0]['folder_path'],
            chunks=chunks
        )

    # Project operations
    def save_project(self, project: Project) -> None:
        """Save a project to database"""
        with self.conn.cursor() as cursor:
            # Insert/update project
            cursor.execute("""
                INSERT INTO projects
                (project_id, corpus_id, preset_id, title, prompt, chapter_count, style_profile)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (project_id) DO UPDATE SET
                    title = EXCLUDED.title,
                    prompt = EXCLUDED.prompt,
                    style_profile = EXCLUDED.style_profile
            """, (
                project.project_id,
                project.corpus_id,
                project.preset_id,
                project.title,
                project.prompt,
                project.chapter_count,
                json.dumps(project.style_profile) if project.style_profile else None
            ))

            # Insert/update chapters
            if project.chapters:
                chapter_data = []
                for chapter in project.chapters:
                    chapter_data.append((
                        project.project_id,
                        chapter.order,
                        chapter.title,
                        chapter.summary,
                        chapter.generated,
                        chapter.content
                    ))

                execute_values(cursor, """
                    INSERT INTO chapters
                    (project_id, order_num, title, summary, generated, content)
                    VALUES %s
                    ON CONFLICT (project_id, order_num) DO UPDATE SET
                        title = EXCLUDED.title,
                        summary = EXCLUDED.summary,
                        generated = EXCLUDED.generated,
                        content = EXCLUDED.content,
                        updated_at = CURRENT_TIMESTAMP
                """, chapter_data)

        self.conn.commit()
        self.conn.commit()
        logger.info(f"Saved project {project.project_id} with {len(project.chapters)} chapters")

    def update_chapter_content(self, project_id: str, order_num: int, content: str) -> None:
        """Update the content of a specific chapter"""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                UPDATE chapters 
                SET content = %s, generated = true, updated_at = CURRENT_TIMESTAMP
                WHERE project_id = %s AND order_num = %s
            """, (content, project_id, order_num))
        self.conn.commit()

    def save_world_setting(self, world: Any) -> None:
        """Save world setting"""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO world_settings (world_id, project_id, description, rules, cultural_notes, geography)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (world_id) DO UPDATE SET
                    description = EXCLUDED.description,
                    rules = EXCLUDED.rules,
                    cultural_notes = EXCLUDED.cultural_notes,
                    geography = EXCLUDED.geography
            """, (
                world.world_id, world.project_id, world.description, 
                json.dumps(world.rules), world.cultural_notes, world.geography
            ))
        self.conn.commit()

    def save_character_profile(self, char: Any) -> None:
        """Save character profile"""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO character_profiles (character_id, project_id, name, role, description, personality, backstory, relationships)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (character_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    role = EXCLUDED.role,
                    description = EXCLUDED.description,
                    personality = EXCLUDED.personality,
                    backstory = EXCLUDED.backstory,
                    relationships = EXCLUDED.relationships
            """, (
                char.character_id, char.project_id, char.name, char.role, char.description,
                char.personality, char.backstory, json.dumps(char.relationships)
            ))
        self.conn.commit()

    def save_writing_rule(self, rule: Any) -> None:
        """Save writing rule"""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO writing_rules (rule_id, project_id, description, category, severity)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (rule_id) DO UPDATE SET
                    description = EXCLUDED.description,
                    category = EXCLUDED.category,
                    severity = EXCLUDED.severity
            """, (
                rule.rule_id, rule.project_id, rule.description, rule.category, rule.severity
            ))
        self.conn.commit()

    def get_writing_rules(self, project_id: str) -> List[Any]:
        """Get all writing rules for a project"""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT rule_id, project_id, description, category, severity 
                FROM writing_rules WHERE project_id = %s
            """, (project_id,))
            rows = cursor.fetchall()
            
        from prompten.models import WritingRule
        rules = []
        if not rows: return []
        
        for r in rows:
            # Assuming RealDictCursor
            if isinstance(r, dict):
                 rules.append(WritingRule(
                    rule_id=r['rule_id'], 
                    project_id=r['project_id'], 
                    description=r['description'], 
                    category=r['category'], 
                    severity=r['severity']
                ))
            else: # tuple fallback
                rules.append(WritingRule(
                    rule_id=r[0], project_id=r[1], description=r[2], category=r[3], severity=r[4]
                ))
        return rules



    def get_project(self, project_id: str) -> Optional[Project]:
        """Retrieve a project from database"""
        # Get project info
        project_row = self._execute_query(
            "SELECT * FROM projects WHERE project_id = %s",
            (project_id,),
            fetch=True
        )

        if not project_row:
            return None

        row = project_row[0]

        # Get chapters
        chapters_rows = self._execute_query("""
            SELECT order_num, title, summary, generated, content
            FROM chapters
            WHERE project_id = %s
            ORDER BY order_num
        """, (project_id,), fetch=True)

        chapters = []
        for chap_row in chapters_rows:
            chapters.append(Chapter(
                order=chap_row['order_num'],
                title=chap_row['title'],
                summary=chap_row['summary'],
                generated=chap_row['generated'],
                content=chap_row['content']
            ))

        return Project(
            project_id=row['project_id'],
            corpus_id=row['corpus_id'],
            preset_id=row['preset_id'],
            title=row['title'],
            prompt=row['prompt'],
            chapter_count=row['chapter_count'],
            style_profile=json.loads(row['style_profile']) if row['style_profile'] else {},
            chapters=chapters
        )

    # Preset operations
    def save_preset(self, preset_id: str, preset_data: Dict[str, Any]) -> None:
        """Save a preset to database"""
        self._execute_query("""
            INSERT INTO presets
            (preset_id, description, include_doc_types, include_scene_types,
             chapter_no_min, chapter_no_max, exclude_nc)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (preset_id) DO UPDATE SET
                description = EXCLUDED.description,
                include_doc_types = EXCLUDED.include_doc_types,
                include_scene_types = EXCLUDED.include_scene_types,
                chapter_no_min = EXCLUDED.chapter_no_min,
                chapter_no_max = EXCLUDED.chapter_no_max,
                exclude_nc = EXCLUDED.exclude_nc
        """, (
            preset_id,
            preset_data.get('description', ''),
            json.dumps(preset_data.get('include_doc_types', [])),
            json.dumps(preset_data.get('include_scene_types', [])),
            preset_data.get('chapter_no_min'),
            preset_data.get('chapter_no_max'),
            preset_data.get('exclude_nc', True)
        ))
        self.conn.commit()

    def get_preset(self, preset_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a preset from database"""
        rows = self._execute_query(
            "SELECT * FROM presets WHERE preset_id = %s",
            (preset_id,),
            fetch=True
        )

        if not rows:
            return None

        row = rows[0]
        return {
            'preset_id': row['preset_id'],
            'description': row['description'],
            'include_doc_types': json.loads(row['include_doc_types'] or '[]'),
            'include_scene_types': json.loads(row['include_scene_types'] or '[]'),
            'chapter_no_min': row['chapter_no_min'],
            'chapter_no_max': row['chapter_no_max'],
            'exclude_nc': row['exclude_nc']
        }

    def get_all_presets(self) -> Dict[str, Dict[str, Any]]:
        """Get all presets"""
        rows = self._execute_query("SELECT * FROM presets", fetch=True)
        presets = {}
        for row in rows:
            presets[row['preset_id']] = {
                'preset_id': row['preset_id'],
                'description': row['description'],
                'include_doc_types': json.loads(row['include_doc_types'] or '[]'),
                'include_scene_types': json.loads(row['include_scene_types'] or '[]'),
                'chapter_no_min': row['chapter_no_min'],
                'chapter_no_max': row['chapter_no_max'],
                'exclude_nc': row['exclude_nc']
            }
        return presets

    def close(self):
        """Close database connection"""
        if hasattr(self, 'conn'):
            self.conn.close()


# Global database instance
_db_instance = None

def get_database():
    """Get database instance (singleton pattern)"""
    global _db_instance
    if _db_instance is None:
        database_url = os.getenv("DATABASE_URL")
        if database_url:
            _db_instance = DatabaseStorage(database_url)
        else:
            # Use in-memory storage for testing/development
            _db_instance = InMemoryStorage()
    return _db_instance