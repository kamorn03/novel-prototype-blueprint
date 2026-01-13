import pytest
import asyncio
from httpx import AsyncClient
import time
import os


class TestIntegrationAsync:
    """Async integration test suite for full workflow"""

    @pytest.mark.asyncio
    async def test_full_workflow_async_corpus_to_chapter(self, async_client: AsyncClient, sample_corpus_folder):
        """Test complete async workflow from corpus indexing to chapter generation."""
        # Step 1: Index corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()
        corpus_id = corpus_data["corpus_id"]

        # Step 2: Bootstrap project from corpus
        project_request = {
            "corpus_id": corpus_id,
            "preset_id": "all-folder",
            "project_title": "Integration Test Novel",
            "project_prompt": "A complete fantasy adventure story",
            "chapter_count": 5
        }

        project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()
        project_id = project_data["project_id"]

        # Step 3: Generate first chapter
        chapter_request = {
            "project_id": project_id,
            "chapter_order": 1,
            "temperature": 0.7,
            "max_tokens": 1500
        }

        chapter_response = await async_client.post("/agent/generate-chapter", json=chapter_request)
        assert chapter_response.status_code == 200
        chapter_data = chapter_response.json()

        # Validate complete workflow
        assert chapter_data["project_id"] == project_id
        assert chapter_data["chapter_order"] == 1
        assert len(chapter_data["content"]) > 0
        assert chapter_data["word_count"] > 0
        assert 0.0 <= chapter_data["anti_copy_score"] <= 1.0

        # Validate project was updated with generated chapter
        # (This would require a GET endpoint, but for now we trust the generation)

    @pytest.mark.asyncio
    async def test_async_workflow_performance(self, async_client: AsyncClient, sample_corpus_folder):
        """Test async workflow performance under load."""
        start_time = time.time()

        # Create multiple corpora concurrently
        corpus_tasks = []
        for i in range(3):
            task = async_client.post("/corpus/index", json={
                "folder_path": sample_corpus_folder,
                "exclude_nc": True
            })
            corpus_tasks.append(task)

        corpus_responses = await asyncio.gather(*corpus_tasks)
        corpus_ids = []

        for response in corpus_responses:
            assert response.status_code == 200
            corpus_ids.append(response.json()["corpus_id"])

        # Bootstrap projects concurrently
        project_tasks = []
        for i, corpus_id in enumerate(corpus_ids):
            project_request = {
                "corpus_id": corpus_id,
                "preset_id": "all-folder",
                "project_title": f"Performance Test Project {i+1}",
                "chapter_count": 3
            }
            task = async_client.post("/projects/bootstrap-from-corpus", json=project_request)
            project_tasks.append(task)

        project_responses = await asyncio.gather(*project_tasks)
        project_ids = []

        for response in project_responses:
            assert response.status_code == 200
            project_ids.append(response.json()["project_id"])

        # Generate chapters concurrently
        chapter_tasks = []
        for project_id in project_ids:
            for chapter_order in range(1, 4):
                chapter_request = {
                    "project_id": project_id,
                    "chapter_order": chapter_order,
                    "temperature": 0.7,
                    "max_tokens": 1000
                }
                task = async_client.post("/agent/generate-chapter", json=chapter_request)
                chapter_tasks.append(task)

        chapter_responses = await asyncio.gather(*chapter_tasks)

        end_time = time.time()
        total_duration = end_time - start_time

        # All chapter generations should succeed
        for response in chapter_responses:
            assert response.status_code == 200
            data = response.json()
            assert len(data["content"]) > 0

        # Full workflow should complete within 30 seconds
        assert total_duration < 30.0, f"Full workflow took too long: {total_duration:.2f}s"

    @pytest.mark.asyncio
    async def test_async_error_recovery_workflow(self, async_client: AsyncClient, sample_corpus_folder):
        """Test async error recovery in workflow."""
        # Step 1: Try to bootstrap project with invalid corpus
        project_request = {
            "corpus_id": "invalid_corpus",
            "preset_id": "all-folder",
            "project_title": "Error Recovery Test"
        }

        response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert response.status_code == 404  # Should fail

        # Step 2: Create valid corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Step 3: Bootstrap project successfully
        project_request["corpus_id"] = corpus_data["corpus_id"]
        project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        # Step 4: Try to generate chapter with invalid project
        chapter_request = {
            "project_id": "invalid_project",
            "chapter_order": 1
        }

        response = await async_client.post("/agent/generate-chapter", json=chapter_request)
        assert response.status_code == 404  # Should fail

        # Step 5: Generate chapter successfully
        chapter_request["project_id"] = project_data["project_id"]
        chapter_response = await async_client.post("/agent/generate-chapter", json=chapter_request)
        assert chapter_response.status_code == 200

    @pytest.mark.asyncio
    async def test_async_concurrent_user_workflows(self, async_client: AsyncClient, sample_corpus_folder):
        """Test multiple users running concurrent workflows."""
        # Simulate 3 users each doing the full workflow
        async def user_workflow(user_id: int):
            # Each user creates their own corpus
            corpus_response = await async_client.post("/corpus/index", json={
                "folder_path": sample_corpus_folder,
                "exclude_nc": True
            })

            assert corpus_response.status_code == 200
            corpus_data = corpus_response.json()

            # Bootstrap project
            project_request = {
                "corpus_id": corpus_data["corpus_id"],
                "preset_id": "all-folder",
                "project_title": f"User {user_id} Novel",
                "chapter_count": 2
            }

            project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
            assert project_response.status_code == 200
            project_data = project_response.json()

            # Generate chapters
            for chapter_order in range(1, 3):
                chapter_request = {
                    "project_id": project_data["project_id"],
                    "chapter_order": chapter_order,
                    "temperature": 0.7,
                    "max_tokens": 1000
                }

                chapter_response = await async_client.post("/agent/generate-chapter", json=chapter_request)
                assert chapter_response.status_code == 200

        # Run all user workflows concurrently
        start_time = time.time()
        await asyncio.gather(*[user_workflow(i) for i in range(1, 4)])
        end_time = time.time()
        duration = end_time - start_time

        # Concurrent workflows should complete efficiently
        assert duration < 25.0, f"Concurrent user workflows took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_async_large_scale_workflow(self, async_client: AsyncClient, large_corpus_folder):
        """Test async workflow with large corpus and many chapters."""
        # Index large corpus
        corpus_response = await async_client.post("/corpus/index", json={
            "folder_path": large_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Bootstrap project with many chapters
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "all-folder",
            "project_title": "Large Scale Test Novel",
            "chapter_count": 20
        }

        start_time = time.time()
        project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        end_time = time.time()
        bootstrap_duration = end_time - start_time

        assert project_response.status_code == 200
        project_data = project_response.json()
        assert len(project_data["chapters"]) == 20

        # Bootstrap should complete within 5 seconds
        assert bootstrap_duration < 5.0, f"Large project bootstrap took too long: {bootstrap_duration:.2f}s"

        # Generate first few chapters concurrently
        chapter_tasks = []
        for chapter_order in range(1, 6):  # Generate first 5 chapters
            chapter_request = {
                "project_id": project_data["project_id"],
                "chapter_order": chapter_order,
                "temperature": 0.7,
                "max_tokens": 1200
            }
            task = async_client.post("/agent/generate-chapter", json=chapter_request)
            chapter_tasks.append(task)

        start_time = time.time()
        chapter_responses = await asyncio.gather(*chapter_tasks)
        end_time = time.time()
        generation_duration = end_time - start_time

        # All should succeed
        for response in chapter_responses:
            assert response.status_code == 200
            data = response.json()
            assert len(data["content"]) > 0

        # Concurrent chapter generation should complete within 20 seconds
        assert generation_duration < 20.0, f"Large scale chapter generation took too long: {generation_duration:.2f}s"

    @pytest.mark.asyncio
    async def test_async_workflow_data_consistency(self, async_client: AsyncClient, sample_corpus_folder):
        """Test data consistency across async workflow operations."""
        # Create corpus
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
            "project_title": "Consistency Test Novel",
            "chapter_count": 3
        }

        project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()
        project_id = project_data["project_id"]

        # Generate chapters sequentially and check consistency
        generated_chapters = []
        for chapter_order in range(1, 4):
            chapter_request = {
                "project_id": project_id,
                "chapter_order": chapter_order,
                "temperature": 0.7,
                "max_tokens": 1000
            }

            response = await async_client.post("/agent/generate-chapter", json=chapter_request)
            assert response.status_code == 200
            data = response.json()

            # Check data consistency
            assert data["project_id"] == project_id
            assert data["chapter_order"] == chapter_order
            assert len(data["content"]) > 0
            assert data["word_count"] > 0

            generated_chapters.append(data)

        # Verify all chapters are unique
        contents = [chapter["content"] for chapter in generated_chapters]
        assert len(set(contents)) == len(contents)  # All contents should be unique

        # Verify chapter orders are correct
        orders = [chapter["chapter_order"] for chapter in generated_chapters]
        assert orders == [1, 2, 3]

    @pytest.mark.asyncio
    async def test_async_workflow_resource_cleanup(self, async_client: AsyncClient, sample_corpus_folder):
        """Test that async workflow properly cleans up resources."""
        # This test ensures no resource leaks in concurrent operations
        initial_tasks = len(asyncio.all_tasks())

        # Run multiple workflows
        workflow_tasks = []
        for i in range(5):
            async def workflow():
                # Create corpus
                corpus_response = await async_client.post("/corpus/index", json={
                    "folder_path": sample_corpus_folder,
                    "exclude_nc": True
                })
                assert corpus_response.status_code == 200

                # Bootstrap and generate
                corpus_data = corpus_response.json()
                project_request = {
                    "corpus_id": corpus_data["corpus_id"],
                    "preset_id": "all-folder",
                    "project_title": f"Cleanup Test {i}",
                    "chapter_count": 1
                }

                project_response = await async_client.post("/projects/bootstrap-from-corpus", json=project_request)
                assert project_response.status_code == 200

                project_data = project_response.json()
                chapter_request = {
                    "project_id": project_data["project_id"],
                    "chapter_order": 1,
                    "temperature": 0.7,
                    "max_tokens": 1000
                }

                chapter_response = await async_client.post("/agent/generate-chapter", json=chapter_request)
                assert chapter_response.status_code == 200

            workflow_tasks.append(workflow())

        await asyncio.gather(*workflow_tasks)

        # Check that tasks are cleaned up (allowing for some background tasks)
        final_tasks = len(asyncio.all_tasks())
        # Should not have accumulated excessive tasks
        assert final_tasks <= initial_tasks + 5  # Allow some tolerance