import pytest
from fastapi.testclient import TestClient


class TestAgent:
    """Test suite for agent endpoints"""

    def test_generate_chapter_success(self, client: TestClient, sample_corpus_folder):
        """Test successful chapter generation."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Test Project for Chapter Generation"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        # Generate first chapter
        chapter_request = {
            "project_id": project_data["project_id"],
            "chapter_order": 1,
            "chapter_title": "The Awakening",
            "chapter_summary": "Hero discovers their powers",
            "target_words": 1500
        }

        response = client.post("/agent/generate-chapter", json=chapter_request)

        assert response.status_code == 200
        data = response.json()

        # Validate response structure
        assert "project_id" in data
        assert "chapter_order" in data
        assert "prompt" in data
        assert "mock_draft" in data
        assert "anti_copy" in data

        # Validate data types
        assert isinstance(data["prompt"], str)
        assert isinstance(data["mock_draft"], str)
        assert isinstance(data["anti_copy"], dict)

        # Validate content
        assert data["project_id"] == project_data["project_id"]
        assert data["chapter_order"] == 1

        # Validate prompt is not empty
        assert len(data["prompt"]) > 0

        # Validate mock draft is not empty
        assert len(data["mock_draft"]) > 0

    def test_generate_chapter_invalid_project_id(self, client: TestClient):
        """Test chapter generation with invalid project ID."""
        chapter_request = {
            "project_id": "invalid_project_id",
            "chapter_order": 1
        }

        response = client.post("/agent/generate-chapter", json=chapter_request)

        # Should fail gracefully
        assert response.status_code == 404

    def test_generate_chapter_minimal_request(self, client: TestClient, sample_corpus_folder):
        """Test chapter generation with minimal required fields."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Minimal Chapter Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        minimal_request = {
            "project_id": project_data["project_id"],
            "chapter_order": 1
        }

        response = client.post("/agent/generate-chapter", json=minimal_request)

        assert response.status_code == 200
        data = response.json()

        assert data["project_id"] == project_data["project_id"]
        assert data["chapter_order"] == 1
        assert "prompt" in data
        assert "mock_draft" in data
        assert "anti_copy" in data

    def test_generate_chapter_with_full_details(self, client: TestClient, sample_corpus_folder):
        """Test chapter generation with all optional fields provided."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Full Details Chapter Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        full_request = {
            "project_id": project_data["project_id"],
            "chapter_order": 2,
            "chapter_title": "The Great Discovery",
            "chapter_summary": "Our heroes discover the ancient secret that changes everything",
            "target_words": 2000
        }

        response = client.post("/agent/generate-chapter", json=full_request)

        assert response.status_code == 200
        data = response.json()

        assert data["chapter_order"] == 2
        assert "prompt" in data
        assert "mock_draft" in data
        assert "anti_copy" in data

    def test_generate_chapter_prompt_structure(self, client: TestClient, sample_corpus_folder):
        """Test that generated prompt has expected structure."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Prompt Structure Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        request_data = {
            "project_id": project_data["project_id"],
            "chapter_order": 1,
            "chapter_title": "Test Chapter",
            "chapter_summary": "A test chapter for validation"
        }

        response = client.post("/agent/generate-chapter", json=request_data)

        assert response.status_code == 200
        data = response.json()

        prompt = data["prompt"]

        # Prompt should contain key sections
        assert "Intent:" in prompt or "intent" in prompt.lower()
        assert "Style Profile:" in prompt or "style" in prompt.lower()
        assert "Examples:" in prompt or "example" in prompt.lower()

        # Should mention chapter format
        assert "Chapter" in prompt or "# Chapter" in prompt

    def test_generate_chapter_anti_copy_structure(self, client: TestClient, sample_corpus_folder):
        """Test that anti-copy check returns expected structure."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Anti-Copy Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        request_data = {
            "project_id": project_data["project_id"],
            "chapter_order": 1
        }

        response = client.post("/agent/generate-chapter", json=request_data)

        assert response.status_code == 200
        data = response.json()

        anti_copy = data["anti_copy"]

        # Validate anti-copy structure
        assert isinstance(anti_copy, dict)
        assert "passed" in anti_copy
        assert "max_similarity" in anti_copy
        assert "action" in anti_copy
        assert "top_matches" in anti_copy
        assert "threshold" in anti_copy

        # Validate data types
        assert isinstance(anti_copy["passed"], bool)
        assert isinstance(anti_copy["max_similarity"], (int, float))
        assert isinstance(anti_copy["action"], str)
        assert isinstance(anti_copy["top_matches"], list)
        assert isinstance(anti_copy["threshold"], (int, float))

        # Validate action is either "accept" or "rewrite"
        assert anti_copy["action"] in ["accept", "rewrite"]

    def test_generate_chapter_invalid_chapter_order(self, client: TestClient, sample_corpus_folder):
        """Test chapter generation with invalid chapter order."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Invalid Chapter Order Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        # Try invalid chapter orders
        invalid_orders = [0, -1, 100]  # 0 and negative should fail, 100 might be beyond chapter count

        for order in invalid_orders:
            chapter_request = {
                "project_id": project_data["project_id"],
                "chapter_order": order
            }

            response = client.post("/agent/generate-chapter", json=chapter_request)
            assert response.status_code in [400, 422]  # FastAPI uses 422 for validation errors

    def test_generate_chapter_anti_copy_edge_cases(self, client: TestClient, sample_corpus_folder):
        """Test anti-copy behavior with edge cases."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Anti-Copy Edge Case Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        # Test with very short draft (should pass easily)
        chapter_request = {
            "project_id": project_data["project_id"],
            "chapter_order": 1,
            "chapter_title": "Short Chapter",
            "chapter_summary": "A very brief summary"
        }

        response = client.post("/agent/generate-chapter", json=chapter_request)
        assert response.status_code == 200
        data = response.json()

        # Short content should pass anti-copy
        assert data["anti_copy"]["passed"] is True

    def test_generate_chapter_concurrent_generation(self, client: TestClient, sample_corpus_folder):
        """Test generating multiple chapters concurrently."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project with more chapters
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Concurrent Generation Test",
            "chapter_count": 5
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        # Generate multiple chapters
        import threading
        results = []

        def generate_chapter(order):
            chapter_request = {
                "project_id": project_data["project_id"],
                "chapter_order": order,
                "chapter_title": f"Chapter {order}",
                "chapter_summary": f"Summary for chapter {order}"
            }

            response = client.post("/agent/generate-chapter", json=chapter_request)
            results.append((order, response.status_code == 200))

        # Start concurrent generation
        threads = []
        for order in range(1, 4):  # Generate first 3 chapters
            thread = threading.Thread(target=generate_chapter, args=(order,))
            threads.append(thread)
            thread.start()

        # Wait for all to complete
        for thread in threads:
            thread.join()

        # All should succeed
        assert all(result[1] for result in results)
        assert len(results) == 3

    def test_generate_chapter_with_very_long_content(self, client: TestClient, sample_corpus_folder):
        """Test chapter generation with very long target word count."""
        # First need to create a corpus and project
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Long Content Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        # Generate chapter with very high word count
        chapter_request = {
            "project_id": project_data["project_id"],
            "chapter_order": 1,
            "chapter_title": "Epic Chapter",
            "chapter_summary": "A very detailed and long chapter",
            "target_words": 10000  # Very high target
        }

        response = client.post("/agent/generate-chapter", json=chapter_request)
        assert response.status_code == 200
        data = response.json()

        # Should handle large targets gracefully
        assert "prompt" in data
        assert "mock_draft" in data
        assert "anti_copy" in data