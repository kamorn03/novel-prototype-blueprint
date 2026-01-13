import pytest
import asyncio
from fastapi.testclient import TestClient
import time


class TestCorpusAsync:
    """Async test suite for corpus endpoints"""

    @pytest.mark.asyncio
    async def test_corpus_index_async_success(self, async_client: TestClient, sample_corpus_folder):
        """Test successful async corpus indexing."""
        start_time = time.time()

        response = async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        end_time = time.time()
        duration = end_time - start_time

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

        # Validate content
        assert data["indexed_files"] > 0
        assert data["indexed_chunks"] > 0
        assert data["excluded_files"] >= 0

        # Performance check - should complete within 2 seconds
        assert duration < 2.0, f"Corpus indexing took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_corpus_index_async_invalid_folder(self, async_client: TestClient):
        """Test async corpus indexing with invalid folder path."""
        response = async_client.post("/corpus/index", json={
            "folder_path": "/invalid/path",
            "exclude_nc": True
        })

        # Should handle gracefully (not crash)
        assert response.status_code == 200
        data = response.json()
        
        # Should return empty results for non-existent folder
        assert data["indexed_files"] == 0
        assert data["indexed_chunks"] == 0
        assert data["excluded_files"] == 0

    @pytest.mark.asyncio
    async def test_corpus_index_async_empty_folder(self, async_client: TestClient):
        """Test async corpus indexing with empty folder."""
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            response = async_client.post("/corpus/index", json={
                "folder_path": temp_dir,
                "exclude_nc": True
            })

            # Should handle empty folder gracefully
            assert response.status_code == 200
            data = response.json()
            assert data["indexed_files"] == 0
            assert data["indexed_chunks"] == 0
            assert data["excluded_files"] == 0

    @pytest.mark.asyncio
    async def test_corpus_index_async_exclude_nc_flag(self, async_client: TestClient, sample_corpus_folder):
        """Test async corpus indexing with exclude_nc flag variations."""
        # Test with exclude_nc = False
        response_include = async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": False
        })

        assert response_include.status_code == 200
        data_include = response_include.json()

        # Test with exclude_nc = True
        response_exclude = async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert response_exclude.status_code == 200
        data_exclude = response_exclude.json()

        # Excluding NC files should process same or fewer files
        assert data_exclude["indexed_files"] <= data_include["indexed_files"]

    @pytest.mark.asyncio
    async def test_corpus_index_async_large_corpus(self, async_client: TestClient, large_corpus_folder):
        """Test async corpus indexing with large corpus for stress testing."""
        start_time = time.time()

        response = async_client.post("/corpus/index", json={
            "folder_path": large_corpus_folder,
            "exclude_nc": True
        })

        end_time = time.time()
        duration = end_time - start_time

        assert response.status_code == 200
        data = response.json()

        # Should process all 50 files
        assert data["indexed_files"] == 50
        assert data["indexed_chunks"] > 0

        # Performance check - should complete within 5 seconds
        assert duration < 5.0, f"Large corpus indexing took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_corpus_index_async_concurrent_operations(self, async_client: TestClient, sample_corpus_folder, large_corpus_folder):
        """Test concurrent async corpus indexing operations."""
        # Run multiple indexing operations concurrently
        async def index_corpus(folder_path):
            response = async_client.post("/corpus/index", json={
                "folder_path": folder_path,
                "exclude_nc": True
            })
            return response

        start_time = time.time()

        # Create concurrent tasks
        tasks = [
            index_corpus(sample_corpus_folder),
            index_corpus(large_corpus_folder),
            index_corpus(sample_corpus_folder)  # Duplicate to test concurrency
        ]

        responses = await asyncio.gather(*tasks)
        end_time = time.time()
        duration = end_time - start_time

        # All should succeed
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert data["indexed_files"] > 0

        # Concurrent operations should complete efficiently
        assert duration < 8.0, f"Concurrent indexing took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_corpus_index_async_stress_test(self, async_client: TestClient, sample_corpus_folder):
        """Stress test async corpus indexing with rapid successive requests."""
        # Perform 10 rapid indexing operations
        start_time = time.time()

        responses = []
        for i in range(10):
            response = async_client.post("/corpus/index", json={
                "folder_path": sample_corpus_folder,
                "exclude_nc": True
            })
            responses.append(response)

        end_time = time.time()
        duration = end_time - start_time

        # All should succeed
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert data["indexed_files"] > 0

        # Stress test should complete within reasonable time
        assert duration < 15.0, f"Stress test took too long: {duration:.2f}s"

    @pytest.mark.asyncio
    async def test_corpus_index_async_error_handling(self, async_client: TestClient):
        """Test async corpus indexing error handling."""
        # Test with missing required fields
        response = async_client.post("/corpus/index", json={})
        assert response.status_code == 422

        # Test with invalid JSON
        response = async_client.post("/corpus/index", content="invalid json")
        assert response.status_code == 422

        # Test with wrong HTTP method
        response = async_client.get("/corpus/index")
        assert response.status_code == 405

    @pytest.mark.asyncio
    async def test_corpus_index_async_response_consistency(self, async_client: TestClient, sample_corpus_folder):
        """Test that async corpus indexing responses are consistent."""
        # Index the same corpus multiple times
        responses = []
        for i in range(3):
            response = async_client.post("/corpus/index", json={
                "folder_path": sample_corpus_folder,
                "exclude_nc": True
            })
            responses.append(response)

        # All should succeed and have consistent structure
        for response in responses:
            assert response.status_code == 200
            data = response.json()

            # Check that all required fields are present
            required_fields = ["corpus_id", "indexed_files", "indexed_chunks", "excluded_files"]
            for field in required_fields:
                assert field in data
                assert data[field] is not None

    @pytest.mark.asyncio
    async def test_corpus_index_async_chunking_quality(self, async_client: TestClient, sample_corpus_folder):
        """Test async corpus indexing chunking quality."""
        response = async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert response.status_code == 200
        data = response.json()

        # Should create reasonable number of chunks
        indexed_files = data["indexed_files"]
        indexed_chunks = data["indexed_chunks"]

        # At least one chunk per file, but not excessively many
        assert indexed_chunks >= indexed_files
        assert indexed_chunks <= indexed_files * 10  # Reasonable upper bound

    @pytest.mark.asyncio
    async def test_corpus_index_async_processing_time_accuracy(self, async_client: TestClient, sample_corpus_folder):
        """Test that async corpus indexing processing time is accurately reported."""
        start_time = time.time()

        response = async_client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        end_time = time.time()
        actual_duration = end_time - start_time

        assert response.status_code == 200
        data = response.json()

        reported_time = data["processing_time"]

        # Reported time should be reasonable (not negative, not excessively large)
        assert reported_time >= 0.0
        assert reported_time <= actual_duration + 1.0  # Allow some tolerance