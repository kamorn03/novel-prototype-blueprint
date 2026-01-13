import pytest
import asyncio
from httpx import AsyncClient
import time


class TestProjectsAsync:
    """Async test suite for projects endpoints"""

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_success(self, async_client: AsyncClient, sample_corpus_folder):
        """Test successful async project bootstrapping."""
        # First, create a corpus
        corpus_response = await async_client.post("/corpus/index", json={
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
            "project_title": "Async Test Novel",
            "project_prompt": "A fantasy adventure with magic and dragons",
            "chapter_count": 10
        }

        start_time = time.time()
        response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        end_time = time.time()
        duration = end_time - start_time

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
        assert data["project_title"] == "Async Test Novel"

        # Validate style profile has expected structure
        style_profile = data["style_profile"]
        assert "top_markers" in style_profile or "voice_hints" in style_profile

        # Performance check - should complete within 2 seconds
        assert duration < 2.0, f"Project bootstrapping took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_invalid_corpus_id(self, async_client: AsyncClient):
        """Test async bootstrapping with invalid corpus ID."""
        project_request = {
            "corpus_id": "invalid_corpus_id",
            "preset_id": "all-folder",
            "project_title": "Test Project"
        }

        response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)

        # Should fail gracefully
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_invalid_preset_id(self, async_client: AsyncClient, sample_corpus_folder):
        """Test async bootstrapping with invalid preset ID."""
        # First create a valid corpus
        corpus_response = await async_client.post("/corpus/index", json={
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

        response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)

        # Should fail gracefully
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_minimal_request(self, async_client: AsyncClient, sample_corpus_folder):
        """Test async bootstrapping with minimal required fields."""
        # First create a valid corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        minimal_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Minimal Async Test Project"
        }

        response = await async_client.post("/projects/bootstrap-from-corpus", json=minimal_request)

        assert response.status_code == 200
        data = response.json()

        assert data["corpus_id"] == corpus_data["corpus_id"]
        assert data["preset_id"] == "all-folder"
        assert data["project_title"] == "Minimal Async Test Project"

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_with_prompt(self, async_client: AsyncClient, sample_corpus_folder):
        """Test async bootstrapping with project prompt."""
        # First create a valid corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        request_with_prompt = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Prompt Async Test Project",
            "project_prompt": "A story about dragons and magic in a medieval world",
            "chapter_count": 20
        }

        response = await async_client.post("/projects/bootstrap-from-corpus", json=request_with_prompt)

        assert response.status_code == 200
        data = response.json()

        assert data["project_title"] == "Prompt Async Test Project"
        # Style profile might incorporate the prompt

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_style_profile_structure(self, async_client: AsyncClient, sample_corpus_folder):
        """Test that async style profile has expected structure."""
        # First create a valid corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        request_data = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Style Profile Async Test"
        }

        response = await async_client.post("/projects/bootstrap-from-corpus", json=request_data)

        assert response.status_code == 200
        data = response.json()

        style_profile = data["style_profile"]
        assert isinstance(style_profile, dict)

        # Style profile should contain heuristic analysis results
        # At minimum, it should not be empty
        assert len(style_profile) > 0

        # Should have expected keys
        expected_keys = ["top_markers", "marker_counts", "voice_hints", "format", "constraints"]
        for key in expected_keys:
            assert key in style_profile

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_different_presets(self, async_client: AsyncClient, sample_corpus_folder):
        """Test async bootstrapping with different preset configurations."""
        # Index corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()
        corpus_id = corpus_data["corpus_id"]

        # Test different presets
        presets_to_test = ["all-folder", "opening-arc", "dialogue-voice"]

        for preset_id in presets_to_test:
            # Bootstrap project with different preset
            project_request = {
                "corpus_id": corpus_id,
                "preset_id": preset_id,
                "project_title": f"Async Test with {preset_id}",
                "chapter_count": 5
            }

            response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
            assert response.status_code == 200
            data = response.json()

            # Validate response structure
            assert data["preset_id"] == preset_id
            assert len(data["chapters"]) == 5  # Should create 5 chapters
            assert isinstance(data["style_profile"], dict)

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_chapter_structure(self, async_client: AsyncClient, sample_corpus_folder):
        """Test that async bootstrapped chapters have correct structure."""
        # Index corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Chapter Structure Test",
            "chapter_count": 3
        }

        response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert response.status_code == 200
        data = response.json()

        chapters = data["chapters"]
        assert len(chapters) == 3

        # Validate each chapter structure
        for i, chapter in enumerate(chapters):
            assert chapter["order"] == i + 1
            assert "title" in chapter
            assert "summary" in chapter
            assert chapter["generated"] is False
            assert chapter["content"] == ""  # Should be empty initially

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_large_chapter_count(self, async_client: AsyncClient, sample_corpus_folder):
        """Test async bootstrapping with large chapter count."""
        # Index corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Large Chapter Count Test",
            "chapter_count": 100  # Large number of chapters
        }

        start_time = time.time()
        response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        end_time = time.time()
        duration = end_time - start_time

        assert response.status_code == 200
        data = response.json()

        # Should create all 100 chapters
        assert len(data["chapters"]) == 100

        # Performance check - should complete within 5 seconds
        assert duration < 5.0, f"Large chapter count bootstrapping took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_bootstrap_project_async_concurrent_operations(self, async_client: AsyncClient, sample_corpus_folder):
        """Test concurrent async project bootstrapping operations."""
        # Create multiple corpora first
        corpus_ids = []
        for i in range(3):
            corpus_response = await async_client.post("/corpus/index", json={
                "folder_path": sample_corpus_folder,
                "exclude_nc": True
            })
            assert corpus_response.status_code == 200
            corpus_data = corpus_response.json()
            corpus_ids.append(corpus_data["corpus_id"])

        # Bootstrap multiple projects concurrently
        tasks = []
        for i, corpus_id in enumerate(corpus_ids):
            project_request = {
                "corpus_id": corpus_id,
                "preset_id": "all-folder",
                "project_title": f"Concurrent Project {i+1}",
                "chapter_count": 5
            }
            task = async_client.post("/projects/bootstrap-from-corpus", json=project_request)
            tasks.append(task)

        start_time = time.time()
        responses = await asyncio.gather(*tasks)
        end_time = time.time()
        duration = end_time - start_time

        # All should succeed
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert len(data["chapters"]) == 5

        # Concurrent operations should complete efficiently
        assert duration < 4.0, f"Concurrent bootstrapping took too long: {duration:.2f}s"