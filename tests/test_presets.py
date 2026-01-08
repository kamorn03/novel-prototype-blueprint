import pytest
from fastapi.testclient import TestClient


class TestPresets:
    """Test suite for presets endpoints"""

    def test_get_presets_success(self, client: TestClient):
        """Test successful retrieval of built-in presets."""
        response = client.get("/presets")

        assert response.status_code == 200
        data = response.json()

        # Should return a list of presets
        assert isinstance(data, dict)
        assert "count" in data
        assert "presets" in data
        assert data["count"] > 0

        # Each preset should have required fields
        for preset in data["presets"]:
            assert "preset_id" in preset
            assert "description" in preset
            assert "include_doc_types" in preset
            assert "include_scene_types" in preset
            assert "exclude_nc" in preset

    def test_get_presets_structure(self, client: TestClient):
        """Test that presets have correct structure."""
        response = client.get("/presets")

        assert response.status_code == 200
        data = response.json()

        # Check that built-in presets are present
        preset_ids = [p["preset_id"] for p in data["presets"]]
        assert "all-folder" in preset_ids
        assert "opening-arc" in preset_ids
        assert "dialogue-voice" in preset_ids

        # Validate specific preset structures
        for preset in data["presets"]:
            assert isinstance(preset["include_doc_types"], list)
            assert isinstance(preset["include_scene_types"], list)
            assert isinstance(preset["exclude_nc"], bool)

    def test_create_custom_preset_success(self, client: TestClient):
        """Test successful creation of custom preset."""
        custom_preset = {
            "preset_id": "custom-test",
            "description": "Custom test preset",
            "include_doc_types": ["chapter", "outline"],
            "include_scene_types": ["dialogue"],
            "chapter_no_min": 1,
            "chapter_no_max": 5,
            "exclude_nc": True
        }

        response = client.post("/presets/custom", json={"preset": custom_preset})

        assert response.status_code == 200
        data = response.json()

        assert "preset_id" in data
        assert data["preset_id"] == "custom-test"