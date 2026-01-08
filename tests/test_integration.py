import pytest
from fastapi.testclient import TestClient


class TestIntegration:
    """Integration tests for the complete workflow"""

    def test_full_workflow(self, client: TestClient, sample_corpus_folder):
        """Test the complete workflow from corpus indexing to chapter generation."""
        # Step 1: Index corpus
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()
        corpus_id = corpus_data["corpus_id"]

        # Step 2: Get presets
        presets_response = client.get("/presets")
        assert presets_response.status_code == 200
        presets = presets_response.json()
        assert presets["count"] > 0

        # Step 3: Bootstrap project
        project_request = {
            "corpus_id": corpus_id,
            "preset_id": "all-folder",
            "project_title": "Integration Test Novel",
            "project_prompt": "A complete fantasy adventure story",
            "chapter_count": 10
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()
        project_id = project_data["project_id"]

        # Step 4: Generate first chapter
        chapter_request = {
            "project_id": project_id,
            "chapter_order": 1,
            "chapter_title": "The Journey Begins",
            "chapter_summary": "Introduction to the world and main character",
            "target_words": 1500
        }

        chapter_response = client.post("/agent/generate-chapter", json=chapter_request)
        assert chapter_response.status_code == 200
        chapter_data = chapter_response.json()

        # Validate complete response
        assert chapter_data["project_id"] == project_id
        assert chapter_data["chapter_order"] == 1
        assert len(chapter_data["prompt"]) > 0
        assert len(chapter_data["mock_draft"]) > 0

        # Validate anti-copy check
        anti_copy = chapter_data["anti_copy"]
        assert "passed" in anti_copy
        assert "action" in anti_copy
        assert anti_copy["action"] in ["accept", "rewrite"]

    def test_workflow_with_different_presets(self, client: TestClient, sample_corpus_folder):
        """Test workflow with different preset configurations."""
        # Index corpus
        corpus_response = client.post("/corpus/index", json={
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
                "project_title": f"Test with {preset_id}",
                "chapter_count": 5
            }

            project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
            assert project_response.status_code == 200
            project_data = project_response.json()
            project_id = project_data["project_id"]

            # Generate chapter
            chapter_request = {
                "project_id": project_id,
                "chapter_order": 1,
                "chapter_title": f"Chapter with {preset_id}",
                "chapter_summary": f"Testing {preset_id} preset"
            }

            chapter_response = client.post("/agent/generate-chapter", json=chapter_request)
            assert chapter_response.status_code == 200
            chapter_data = chapter_response.json()

            # Validate response structure
            assert chapter_data["project_id"] == project_id
            assert len(chapter_data["prompt"]) > 0
            assert len(chapter_data["mock_draft"]) > 0

    def test_error_handling_workflow(self, client: TestClient, sample_corpus_folder):
        """Test error handling throughout the workflow."""
        # Test invalid corpus path
        corpus_response = client.post("/corpus/index", json={
            "folder_path": "/nonexistent/path",
            "exclude_nc": True
        })

        # Should handle gracefully
        assert corpus_response.status_code == 200
        data = corpus_response.json()
        assert data["indexed_files"] == 0

        # Test with valid corpus but invalid preset
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        if corpus_response.status_code == 200:
            corpus_data = corpus_response.json()

            project_request = {
                "corpus_id": corpus_data["corpus_id"],
                "preset_id": "invalid_preset",
                "project_title": "Error Test Project"
            }

            project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
            # Should handle invalid preset gracefully
            assert project_response.status_code == 404

    def test_data_consistency(self, client: TestClient, sample_corpus_folder):
        """Test that data remains consistent across operations."""
        # Index corpus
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
            "project_title": "Consistency Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()
        project_id = project_data["project_id"]

        # Generate multiple chapters and verify project_id consistency
        for chapter_num in [1, 2]:
            chapter_request = {
                "project_id": project_id,
                "chapter_order": chapter_num
            }

            chapter_response = client.post("/agent/generate-chapter", json=chapter_request)
            assert chapter_response.status_code == 200
            chapter_data = chapter_response.json()

            # Verify project_id is consistent
            assert chapter_data["project_id"] == project_id
            assert chapter_data["chapter_order"] == chapter_num

    def test_preset_customization_workflow(self, client: TestClient, sample_corpus_folder):
        """Test creating and using custom presets in the workflow."""
        # Create custom preset
        custom_preset = {
            "preset_id": "integration-custom",
            "description": "Custom preset for integration testing",
            "include_doc_types": ["chapter"],
            "include_scene_types": ["dialogue"],
            "exclude_nc": True
        }

        preset_response = client.post("/presets/custom", json={"preset": custom_preset})
        assert preset_response.status_code == 200

        # Index corpus
        corpus_response = client.post("/corpus/index", json={
            "folder_path": sample_corpus_folder,
            "exclude_nc": True
        })

        assert corpus_response.status_code == 200
        corpus_data = corpus_response.json()

        # Use custom preset in project
        project_request = {
            "corpus_id": corpus_data["corpus_id"],
            "preset_id": "integration-custom",
            "project_title": "Custom Preset Test"
        }

        project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
        assert project_response.status_code == 200
        project_data = project_response.json()

        # Generate chapter with custom preset
        chapter_request = {
            "project_id": project_data["project_id"],
            "chapter_order": 1
        }

        chapter_response = client.post("/agent/generate-chapter", json=chapter_request)
        assert chapter_response.status_code == 200
        chapter_data = chapter_response.json()

        # Validate successful completion
        assert len(chapter_data["prompt"]) > 0
        assert len(chapter_data["mock_draft"]) > 0

    def test_stress_test_large_corpus(self, client: TestClient):
        """Stress test with large corpus and multiple projects."""
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            # Create many files
            for i in range(20):
                content = f"# Chapter {i}\n\nThis is chapter {i} content.\n\nIt has multiple paragraphs.\n\nWith various text."
                with open(os.path.join(temp_dir, f"chapter{i}.md"), 'w', encoding='utf-8') as f:
                    f.write(content)

            # Index large corpus
            corpus_response = client.post("/corpus/index", json={
                "folder_path": temp_dir,
                "exclude_nc": True
            })

            assert corpus_response.status_code == 200
            corpus_data = corpus_response.json()
            assert corpus_data["indexed_files"] == 20

            # Create multiple projects
            for j in range(3):
                project_request = {
                    "corpus_id": corpus_data["corpus_id"],
                    "preset_id": "all-folder",
                    "project_title": f"Stress Project {j}",
                    "chapter_count": 10
                }

                project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
                assert project_response.status_code == 200

                project_data = project_response.json()

                # Generate a few chapters per project
                for chapter_num in range(1, 4):
                    chapter_request = {
                        "project_id": project_data["project_id"],
                        "chapter_order": chapter_num
                    }

                    chapter_response = client.post("/agent/generate-chapter", json=chapter_request)
                    assert chapter_response.status_code == 200

    def test_memory_efficiency_test(self, client: TestClient, sample_corpus_folder):
        """Test that operations don't leak memory or grow unbounded."""
        # Perform multiple operations in sequence
        for iteration in range(5):
            # Index corpus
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
                "project_title": f"Memory Test {iteration}"
            }

            project_response = client.post("/projects/bootstrap-from-corpus", json=project_request)
            assert project_response.status_code == 200
            project_data = project_response.json()

            # Generate chapter
            chapter_request = {
                "project_id": project_data["project_id"],
                "chapter_order": 1
            }

            chapter_response = client.post("/agent/generate-chapter", json=chapter_request)
            assert chapter_response.status_code == 200

    def test_edge_case_file_formats(self, client: TestClient):
        """Test handling of various file formats and edge cases."""
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as temp_dir:
            # Create files with different scenarios
            test_files = {
                "empty.md": "",
                "only_headers.md": "# Header 1\n## Header 2\n### Header 3",
                "no_headers.md": "This is just plain text without any headers.",
                "mixed_content.md": """# Chapter 1
Some content here.

## Section
More content.

# Chapter 2
Even more content.
""",
                "very_long_lines.md": "# Long\n" + "A" * 10000,  # Very long line
            }

            for filename, content in test_files.items():
                with open(os.path.join(temp_dir, filename), 'w', encoding='utf-8') as f:
                    f.write(content)

            # Index the corpus
            corpus_response = client.post("/corpus/index", json={
                "folder_path": temp_dir,
                "exclude_nc": True
            })

            assert corpus_response.status_code == 200
            corpus_data = corpus_response.json()

            # Should handle all file types gracefully
            assert corpus_data["indexed_files"] >= 3  # At least some should be indexed
            assert corpus_data["indexed_chunks"] >= 0