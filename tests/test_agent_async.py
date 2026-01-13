import pytest
import asyncio
from httpx import AsyncClient
import time
import json


class TestAgentAsync:
    """Async test suite for agent endpoints"""

    @pytest.mark.asyncio
    async def test_generate_chapter_async_success(self, async_client: AsyncClient, sample_corpus_folder, sample_project):
        """Test successful async chapter generation."""
        project_id = sample_project["project_id"]
        chapter_order = 1

        generate_request = {
            "project_id": project_id,
            "chapter_order": chapter_order,
            "temperature": 0.7,
            "max_tokens": 1000
        }

        start_time = time.time()
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        end_time = time.time()
        duration = end_time - start_time

        assert response.status_code == 200
        data = response.json()

        # Validate response structure
        assert "chapter_id" in data
        assert "project_id" in data
        assert "chapter_order" in data
        assert "content" in data
        assert "word_count" in data
        assert "generated_at" in data
        assert "anti_copy_score" in data

        # Validate data types
        assert isinstance(data["chapter_id"], str)
        assert isinstance(data["content"], str)
        assert isinstance(data["word_count"], int)
        assert isinstance(data["anti_copy_score"], float)

        # Validate content
        assert data["project_id"] == project_id
        assert data["chapter_order"] == chapter_order
        assert len(data["content"]) > 0
        assert data["word_count"] > 0
        assert 0.0 <= data["anti_copy_score"] <= 1.0

        # Performance check - should complete within 10 seconds
        assert duration < 10.0, f"Chapter generation took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_generate_chapter_async_invalid_project_id(self, async_client: AsyncClient):
        """Test async chapter generation with invalid project ID."""
        generate_request = {
            "project_id": "invalid_project_id",
            "chapter_order": 1
        }

        response = await async_client.post("/agent/generate-chapter", json=generate_request)

        # Should fail gracefully
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_generate_chapter_async_invalid_chapter_order(self, async_client: AsyncClient, sample_project):
        """Test async chapter generation with invalid chapter order."""
        project_id = sample_project["project_id"]

        # Test negative chapter order
        generate_request = {
            "project_id": project_id,
            "chapter_order": -1
        }

        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 422  # Validation error

        # Test chapter order 0
        generate_request["chapter_order"] = 0
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 422

        # Test chapter order beyond project chapters
        generate_request["chapter_order"] = 1000
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_generate_chapter_async_temperature_bounds(self, async_client: AsyncClient, sample_project):
        """Test async chapter generation with temperature bounds."""
        project_id = sample_project["project_id"]

        # Test minimum temperature
        generate_request = {
            "project_id": project_id,
            "chapter_order": 1,
            "temperature": 0.0
        }

        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 200

        # Test maximum temperature
        generate_request["temperature"] = 2.0
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 200

        # Test invalid temperature (too low)
        generate_request["temperature"] = -0.1
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 422

        # Test invalid temperature (too high)
        generate_request["temperature"] = 2.1
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_generate_chapter_async_max_tokens_bounds(self, async_client: AsyncClient, sample_project):
        """Test async chapter generation with max tokens bounds."""
        project_id = sample_project["project_id"]

        # Test minimum max_tokens
        generate_request = {
            "project_id": project_id,
            "chapter_order": 1,
            "max_tokens": 100
        }

        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 200

        # Test maximum max_tokens
        generate_request["max_tokens"] = 8000
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 200

        # Test invalid max_tokens (too low)
        generate_request["max_tokens"] = 50
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 422

        # Test invalid max_tokens (too high)
        generate_request["max_tokens"] = 10000
        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_generate_chapter_async_anti_copy_validation(self, async_client: AsyncClient, sample_project):
        """Test async chapter generation anti-copy validation."""
        project_id = sample_project["project_id"]

        generate_request = {
            "project_id": project_id,
            "chapter_order": 1,
            "temperature": 0.7,
            "max_tokens": 1000
        }

        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 200
        data = response.json()

        # Anti-copy score should be reasonable
        anti_copy_score = data["anti_copy_score"]
        assert 0.0 <= anti_copy_score <= 1.0

        # If score is too low, it might indicate copying
        # For this test, we'll just ensure it's calculated
        assert isinstance(anti_copy_score, float)

    @pytest.mark.asyncio
    async def test_generate_chapter_async_content_quality(self, async_client: AsyncClient, sample_project):
        """Test async chapter generation content quality."""
        project_id = sample_project["project_id"]

        generate_request = {
            "project_id": project_id,
            "chapter_order": 1,
            "temperature": 0.7,
            "max_tokens": 2000
        }

        response = await async_client.post("/agent/generate-chapter", json=generate_request)
        assert response.status_code == 200
        data = response.json()

        content = data["content"]
        word_count = data["word_count"]

        # Content should be substantial
        assert len(content) > 500  # At least 500 characters
        assert word_count > 100   # At least 100 words

        # Content should contain narrative elements
        # (This is a basic check - more sophisticated analysis would be needed)
        assert any(word in content.lower() for word in ["the", "and", "was", "had"])

    @pytest.mark.asyncio
    async def test_generate_chapter_async_multiple_chapters(self, async_client: AsyncClient, sample_project):
        """Test async generation of multiple chapters in sequence."""
        project_id = sample_project["project_id"]

        # Generate first chapter
        generate_request_1 = {
            "project_id": project_id,
            "chapter_order": 1,
            "temperature": 0.7,
            "max_tokens": 1000
        }

        response_1 = await async_client.post("/agent/generate-chapter", json=generate_request_1)
        assert response_1.status_code == 200
        data_1 = response_1.json()

        # Generate second chapter
        generate_request_2 = {
            "project_id": project_id,
            "chapter_order": 2,
            "temperature": 0.7,
            "max_tokens": 1000
        }

        response_2 = await async_client.post("/agent/generate-chapter", json=generate_request_2)
        assert response_2.status_code == 200
        data_2 = response_2.json()

        # Chapters should be different
        assert data_1["content"] != data_2["content"]
        assert data_1["chapter_order"] == 1
        assert data_2["chapter_order"] == 2

    @pytest.mark.asyncio
    async def test_generate_chapter_async_concurrent_generation(self, async_client: AsyncClient, sample_project):
        """Test concurrent async chapter generation."""
        project_id = sample_project["project_id"]

        # Generate multiple chapters concurrently
        tasks = []
        for chapter_order in range(1, 4):  # Chapters 1, 2, 3
            generate_request = {
                "project_id": project_id,
                "chapter_order": chapter_order,
                "temperature": 0.7,
                "max_tokens": 1000
            }
            task = async_client.post("/agent/generate-chapter", json=generate_request)
            tasks.append(task)

        start_time = time.time()
        responses = await asyncio.gather(*tasks)
        end_time = time.time()
        duration = end_time - start_time

        # All should succeed
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert len(data["content"]) > 0
            assert data["word_count"] > 0

        # Concurrent generation should be efficient
        assert duration < 15.0, f"Concurrent chapter generation took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_generate_chapter_async_stress_test(self, async_client: AsyncClient, sample_project):
        """Stress test async chapter generation with multiple rapid requests."""
        project_id = sample_project["project_id"]

        # Generate 10 chapters rapidly
        tasks = []
        for i in range(10):
            chapter_order = (i % 3) + 1  # Cycle through chapters 1, 2, 3
            generate_request = {
                "project_id": project_id,
                "chapter_order": chapter_order,
                "temperature": 0.8,
                "max_tokens": 800
            }
            task = async_client.post("/agent/generate-chapter", json=generate_request)
            tasks.append(task)

        start_time = time.time()
        responses = await asyncio.gather(*tasks)
        end_time = time.time()
        duration = end_time - start_time

        # All should succeed
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert len(data["content"]) > 0

        # Stress test should complete within reasonable time
        assert duration < 30.0, f"Stress test took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_generate_chapter_async_error_handling(self, async_client: AsyncClient, sample_project):
        """Test async chapter generation error handling."""
        project_id = sample_project["project_id"]

        # Test with missing required fields
        incomplete_request = {
            "project_id": project_id
            # Missing chapter_order
        }

        response = await async_client.post("/agent/generate-chapter", json=incomplete_request)
        assert response.status_code == 422

        # Test with invalid JSON
        response = await async_client.post("/agent/generate-chapter", content="invalid json")
        assert response.status_code == 422

        # Test with empty request
        response = await async_client.post("/agent/generate-chapter", json={})
        assert response.status_code == 422