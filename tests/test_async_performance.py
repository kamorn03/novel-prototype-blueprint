import pytest
import asyncio
from httpx import AsyncClient


class TestAsyncPerformance:
    """Async performance and concurrency tests"""

    @pytest.mark.asyncio
    async def test_async_corpus_index_performance(self, async_client: AsyncClient, sample_corpus_folder):
        """Test corpus indexing performance with async client."""
        request_data = {
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        }

        response = await async_client.post("/corpus/index", json=request_data)

        assert response.status_code == 200
        data = response.json()

        # Should complete within reasonable time
        assert data["indexed_files"] > 0
        assert data["indexed_chunks"] > 0

    @pytest.mark.asyncio
    async def test_concurrent_chapter_generation(self, async_client: AsyncClient, sample_corpus_folder):
        """Test concurrent chapter generation using async client."""
        # Setup: create corpus and project
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()
        corpus_id = corpus_data["corpus_id"]

        project_request = {
            "corpus_id": corpus_id,
            "preset_id": "all-folder",
            "project_title": "Async Concurrent Test",
            "chapter_count": 5
        }

        project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()
        project_id = project_data["project_id"]

        # Generate multiple chapters concurrently
        async def generate_single_chapter(order: int):
            chapter_request = {
                "project_id": project_id,
                "chapter_order": order,
                "chapter_title": f"Async Chapter {order}",
                "chapter_summary": f"Summary for async chapter {order}"
            }

            response = await async_client.post("/agent/generate-chapter", json=chapter_request)
            return response.status_code == 200

        # Run 3 concurrent generations
        tasks = [generate_single_chapter(i) for i in range(1, 4)]
        results = await asyncio.gather(*tasks)

        # All should succeed
        assert all(results)

    @pytest.mark.asyncio
    async def test_async_error_handling(self, async_client: AsyncClient):
        """Test async error handling."""
        # Test invalid project ID
        chapter_request = {
            "project_id": "invalid_async_project",
            "chapter_order": 1
        }

        response = await async_client.post("/agent/generate-chapter", json=chapter_request)
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_async_large_payload(self, async_client: AsyncClient, sample_corpus_folder):
        """Test handling large payloads asynchronously."""
        # Create corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        corpus_data = corpus_response.json()
        corpus_id = corpus_data["corpus_id"]

        # Create project with large chapter count
        project_request = {
            "corpus_id": corpus_id,
            "preset_id": "all-folder",
            "project_title": "Large Payload Test",
            "chapter_count": 50,
            "project_prompt": "A very detailed story about " + "magic and adventure " * 100  # Make prompt large
        }

        project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200

    @pytest.mark.asyncio
    async def test_async_timeout_simulation(self, async_client: AsyncClient, sample_corpus_folder):
        """Test behavior under simulated timeout conditions."""
        # Create corpus and project
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        corpus_data = corpus_response.json()

        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Timeout Test"
        }

        project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        project_data = project_response.json()

        # Generate chapter with very high word count (simulating long processing)
        chapter_request = {
            "project_id": project_data["project_id"],
            "chapter_order": 1,
            "target_words": 50000  # Extremely high target
        }

        response = await async_client.post("/agent/generate-chapter", json=chapter_request)
        # Should still complete (even if mock doesn't generate that much content)
        assert response.status_code == 200