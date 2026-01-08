import os
import psycopg2
from psycopg2.extras import execute_values
import numpy as np
from typing import List, Dict, Any
import json

class VectorStorage:
    def __init__(self, database_url: str = None):
        self.database_url = database_url or os.getenv("DATABASE_URL")
        self.conn = psycopg2.connect(self.database_url)
        self.embedding_model = "text-embedding-ada-002"  # or sentence-transformers model
        self.embedding_dim = 1536  # OpenAI ada-002 dimension

    def store_chunk_embeddings(self, corpus_id: str, chunks: List[Dict[str, Any]], embeddings: List[List[float]]):
        """Store corpus chunks with their embeddings"""
        with self.conn.cursor() as cursor:
            # Prepare data for bulk insert
            data = []
            for chunk, embedding in zip(chunks, embeddings):
                data.append((
                    corpus_id,
                    chunk['text'],
                    chunk['source_path'],
                    chunk['doc_type'],
                    chunk['scene_type'],
                    chunk['chapter_no'],
                    chunk['rating_hint'],
                    embedding,
                    self.embedding_model
                ))

            execute_values(cursor,
                """
                INSERT INTO corpus_chunks
                (corpus_id, text, source_path, doc_type, scene_type, chapter_no, rating_hint, embedding, embedding_model)
                VALUES %s
                """,
                data
            )
        self.conn.commit()

    def find_similar_chunks(self, query_embedding: List[float], corpus_id: str = None,
                          doc_type: str = None, scene_type: str = None,
                          limit: int = 10, threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Find similar chunks using vector similarity search"""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT * FROM find_similar_chunks(%s, %s, %s, %s, %s, %s)
            """, (query_embedding, corpus_id, doc_type, scene_type, limit, threshold))

            columns = [desc[0] for desc in cursor.description]
            results = []
            for row in cursor.fetchall():
                result = dict(zip(columns, row))
                # Convert numpy arrays back to lists if needed
                if isinstance(result['similarity_score'], np.ndarray):
                    result['similarity_score'] = float(result['similarity_score'][0])
                results.append(result)
            return results

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts (placeholder - integrate with actual embedding model)"""
        # This is a placeholder. In practice, you'd use:
        # - OpenAI: openai.Embedding.create()
        # - Sentence Transformers: model.encode(texts)
        # - Other embedding services

        # For now, return random vectors as example
        np.random.seed(42)  # For reproducible results
        return np.random.rand(len(texts), self.embedding_dim).tolist()

# Example usage for fine-tuning data preparation
def prepare_fine_tuning_data(project_id: str, storage: VectorStorage) -> Dict[str, Any]:
    """Prepare data for LLM fine-tuning from vector search results"""
    # Get all chapters for the project
    with storage.conn.cursor() as cursor:
        cursor.execute("""
            SELECT order_num, title, summary, content
            FROM chapters
            WHERE project_id = %s AND generated = true
            ORDER BY order_num
        """, (project_id,))

        chapters = cursor.fetchall()

    fine_tuning_data = []
    for chapter in chapters:
        order_num, title, summary, content = chapter

        # Find similar chunks for context
        query_text = f"{title} {summary}"
        query_embedding = storage.generate_embeddings([query_text])[0]

        similar_chunks = storage.find_similar_chunks(
            query_embedding=query_embedding,
            limit=5,
            threshold=0.75
        )

        # Create fine-tuning example
        context = "\n".join([chunk['text'] for chunk in similar_chunks[:3]])
        fine_tuning_data.append({
            "messages": [
                {"role": "system", "content": "You are a novel writing assistant."},
                {"role": "user", "content": f"Write a chapter with title '{title}' and summary: {summary}\n\nContext from similar works:\n{context}"},
                {"role": "assistant", "content": content}
            ]
        })

    return {"fine_tuning_data": fine_tuning_data}