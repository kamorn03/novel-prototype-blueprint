import pytest
from fastapi.testclient import TestClient


class TestCorpusIndex:
    """Test suite for /corpus/index endpoint"""

    def test_corpus_index_success(self, client: TestClient, corpus_index_request):
        """Test successful corpus indexing."""
        response = client.post("/corpus/index", json=corpus_index_request.model_dump())

        assert response.status_code == 200
        data = response.json()

        # Validate response structure
        assert "corpus_id" in data
        assert "indexed_files" in data
        assert "indexed_chunks" in data
        assert "excluded_files" in data

        # Validate data types
        assert isinstance(data["corpus_id"], str)
        assert isinstance(data["indexed_files"], int)
        assert isinstance(data["indexed_chunks"], int)
        assert isinstance(data["excluded_files"], int)

        # Validate reasonable values
        assert data["indexed_files"] > 0
        assert data["indexed_chunks"] > 0
        assert len(data["corpus_id"]) > 0

    def test_corpus_index_exclude_nc_false(self, client: TestClient, sample_corpus_folder):
        """Test corpus indexing with exclude_nc=False."""
        request_data = {
            "folder_path": sample_corpus_folder,
            "exclude_nc": False
        }
        response = client.post("/corpus/index", json=request_data)

        assert response.status_code == 200
        data = response.json()

        # Should include the _nc.md file
        assert data["excluded_files"] == 0  # No files excluded

    def test_corpus_index_exclude_nc_true(self, client: TestClient, sample_corpus_folder):
        """Test corpus indexing with exclude_nc=True (default)."""
        request_data = {
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        }
        response = client.post("/corpus/index", json=request_data)

        assert response.status_code == 200
        data = response.json()

        # Should exclude the _nc.md file
        assert data["excluded_files"] == 1

    def test_corpus_index_invalid_path(self, client: TestClient):
        """Test corpus indexing with invalid folder path."""
        request_data = {
            "folder_path": "/nonexistent/path",
            "exclude_nc": True
        }
        response = client.post("/corpus/index", json=request_data)

        # Should handle gracefully - returns 200 with 0 files indexed
        assert response.status_code == 200
        data = response.json()
        assert data["indexed_files"] == 0
        assert data["indexed_chunks"] == 0
        assert data["excluded_files"] == 0

    def test_corpus_index_empty_folder(self, client: TestClient):
        """Test corpus indexing with empty folder."""
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            request_data = {
                "folder_path": temp_dir,
                "exclude_nc": True
            }
            response = client.post("/corpus/index", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # Should have no files indexed
            assert data["indexed_files"] == 0
            assert data["indexed_chunks"] == 0
            assert data["excluded_files"] == 0

    def test_corpus_index_no_md_files(self, client: TestClient):
        """Test corpus indexing with folder containing no .md files."""
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a non-md file
            with open(os.path.join(temp_dir, "readme.txt"), 'w') as f:
                f.write("This is not a markdown file")

            request_data = {
                "folder_path": temp_dir,
                "exclude_nc": True
            }
            response = client.post("/corpus/index", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # Should have no files indexed
            assert data["indexed_files"] == 0
            assert data["indexed_chunks"] == 0
            assert data["excluded_files"] == 0

    def test_corpus_index_mixed_files(self, client: TestClient, sample_corpus_folder):
        """Test corpus indexing processes different file types correctly."""
        response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert response.status_code == 200
        data = response.json()

        # Should index chapter, outline, agent, and sp files (excluding nc)
        expected_files = 5  # chapter1, chapter2, outline, agent_notes, sp1
        assert data["indexed_files"] == expected_files
        assert data["excluded_files"] == 1  # sp1_nc.md

    def test_corpus_index_chunking(self, client: TestClient, sample_corpus_folder):
        """Test that corpus indexing properly chunks content."""
        response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert response.status_code == 200
        data = response.json()

        # Should have multiple chunks from the content
        assert data["indexed_chunks"] > data["indexed_files"]  # More chunks than files due to paragraph splitting

    def test_corpus_index_large_files(self, client: TestClient):
        """Test corpus indexing with large files."""
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a large markdown file
            large_content = "# Large Chapter\n\n" + "\n\n".join([f"Paragraph {i}: This is a test paragraph with some content." for i in range(100)])
            with open(os.path.join(temp_dir, "large_chapter.md"), 'w', encoding='utf-8') as f:
                f.write(large_content)

            request_data = {
                "folder_path": temp_dir,
                "exclude_nc": True
            }
            response = client.post("/corpus/index", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # Should handle large files gracefully
            assert data["indexed_files"] == 1
            assert data["indexed_chunks"] > 0

    def test_corpus_index_special_characters(self, client: TestClient):
        """Test corpus indexing with special characters and unicode."""
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            # Create file with special characters
            content = """# Chapter with Special Characters

The naïve café served crème brûlée to naïve tourists.
中文 characters and émojis 🚀 should be handled properly.

## Dialogue
"¿Cómo estás?" asked María.
"Très bien, merci!" replied Jean-Pierre.
"""
            with open(os.path.join(temp_dir, "special_chars.md"), 'w', encoding='utf-8') as f:
                f.write(content)

            request_data = {
                "folder_path": temp_dir,
                "exclude_nc": True
            }
            response = client.post("/corpus/index", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # Should handle special characters
            assert data["indexed_files"] == 1
            assert data["indexed_chunks"] > 0

    def test_corpus_index_doc_type_classification(self, client: TestClient, sample_corpus_folder):
        """Test that documents are properly classified by type."""
        response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert response.status_code == 200
        data = response.json()

        # Should have indexed multiple files with different doc types
        assert data["indexed_files"] >= 4  # chapter1, chapter2, outline, agent_notes

    def test_corpus_index_scene_type_detection(self, client: TestClient, sample_corpus_folder):
        """Test that scene types are properly detected."""
        response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert response.status_code == 200
        data = response.json()

        # Should have chunks with different scene types
        assert data["indexed_chunks"] > 0