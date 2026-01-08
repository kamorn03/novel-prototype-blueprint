import pytest
from fastapi.testclient import TestClient


class TestProjects:
    """Test suite for projects endpoints"""

    def test_bootstrap_project_success(self, client: TestClient, sample_corpus_folder):
        """Test successful project bootstrapping."""
        # First, create a corpus
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()
        corpus_id = corpus_data["corpus_id"]

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_id,
            "preset_id": "all-folder",
            "project_title": "Test Novel",
            "project_prompt": "A fantasy adventure with magic and dragons",
            "chapter_count": 10
        }

        response = client.post("/projects/bootstrap-from-corpus", json=project_request)

        assert response.status_code == 200
        data = response.json()

        # Validate response structure
        assert "project_id" in data
        assert "corpus_id" in data
        assert "preset_id" in data
        assert "project_title" in data
        assert "style_profile" in data
        assert "chapters" in data

        # Validate data types
        assert isinstance(data["project_id"], str)
        assert isinstance(data["style_profile"], dict)
        assert isinstance(data["chapters"], list)

        # Validate content
        assert data["corpus_id"] == corpus_id
        assert data["preset_id"] == "all-folder"
        assert data["project_title"] == "Test Novel"

        # Validate style profile has expected structure
        style_profile = data["style_profile"]
        assert "top_markers" in style_profile or "voice_hints" in style_profile

    def test_bootstrap_project_invalid_corpus_id(self, client: TestClient):
        """Test bootstrapping with invalid corpus ID."""
        project_request = {
            "corpus_id": "invalid_corpus_id",
            "preset_id": "all-folder",
            "project_title": "Test Project"
        }

        response = client.post("/projects/bootstrap-from-corpus", json=project_request)

        # Should fail gracefully
        assert response.status_code == 404

    def test_bootstrap_project_invalid_preset_id(self, client: TestClient, sample_corpus_folder):
        """Test bootstrapping with invalid preset ID."""
        # First create a valid corpus
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "invalid_preset_id",
            "project_title": "Test Project"
        }

        response = client.post("/projects/bootstrap-from-corpus", json=project_request)

        # Should fail gracefully
        assert response.status_code == 404

    def test_bootstrap_project_minimal_request(self, client: TestClient, sample_corpus_folder):
        """Test bootstrapping with minimal required fields."""
        # First create a valid corpus
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        minimal_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Minimal Test Project"
        }

        response = client.post("/projects/bootstrap-from-corpus", json=minimal_request)

        assert response.status_code == 200
        data = response.json()

        assert data["corpus_id"] == corpus_data["corpus_id"]
        assert data["preset_id"] == "all-folder"
        assert data["project_title"] == "Minimal Test Project"

    def test_bootstrap_project_with_prompt(self, client: TestClient, sample_corpus_folder):
        """Test bootstrapping with project prompt."""
        # First create a valid corpus
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        request_with_prompt = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Prompt Test Project",
            "project_prompt": "A story about dragons and magic in a medieval world",
            "chapter_count": 20
        }

        response = client.post("/projects/bootstrap-from-corpus", json=request_with_prompt)

        assert response.status_code == 200
        data = response.json()

        assert data["project_title"] == "Prompt Test Project"
        # Style profile might incorporate the prompt

    def test_bootstrap_project_style_profile_structure(self, client: TestClient, sample_corpus_folder):
        """Test that style profile has expected structure."""
        # First create a valid corpus
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        request_data = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Style Profile Test"
        }

        response = client.post("/projects/bootstrap-from-corpus", json=request_data)

        assert response.status_code == 200
        data = response.json()

        style_profile = data["style_profile"]
        assert isinstance(style_profile, dict)

        # Style profile should contain heuristic analysis results
        # At minimum, it should not be empty
        assert len(style_profile) > 0