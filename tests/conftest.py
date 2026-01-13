import pytest
import asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient
import os
import tempfile
import shutil
from typing import AsyncGenerator

# Import after setting up environment
# Unset DATABASE_URL to force in-memory storage for testing
os.environ["DATABASE_URL"] = ""

from main import app
from prompten.models import CorpusIndexRequest, BootstrapProjectRequest, GenerateChapterRequest


@pytest.fixture(scope="session")
def client() -> TestClient:
    """Create a FastAPI TestClient for testing."""
    from main import _load_presets
    _load_presets()  # Manually load presets for testing
    return TestClient(app)


@pytest.fixture(scope="session")
def async_client() -> TestClient:
    """Create a FastAPI TestClient for testing."""
    from main import _load_presets
    _load_presets()  # Manually load presets for testing

    # Use FastAPI TestClient which supports async internally
    client = TestClient(app)
    return client


@pytest.fixture
def sample_corpus_folder():
    """Create a temporary folder with sample .md files for testing."""
    temp_dir = tempfile.mkdtemp()

    # Create sample files
    files_content = {
        "chapter1.md": """# Chapter 1: The Beginning

The hero entered the dark forest. His heart pounded with fear.

"Where are we going?" she asked, her voice trembling.

"We must find the ancient artifact," he replied firmly.

---

## Main Characters
- Hero: Brave warrior
- Companion: Wise guide

---

## Chapter 1

The journey begins in the misty mountains.""",

        "chapter2.md": """# Chapter 2: The Discovery

They found the hidden cave. Light filtered through cracks in the stone.

"This is incredible," she whispered.

The artifact glowed with mysterious energy.""",

        "outline.md": """# Story Outline

This is the outline for our epic tale.
It contains the main plot points and character arcs.

Key elements:
- Hero's journey
- Magical artifacts
- Ancient prophecies""",

        "agent_notes.md": """# Agent Notes

Character motivations:
- Hero seeks redemption
- Villain wants power
- Love interest provides balance""",

        "sp1.md": """# Special Content 1

This is special content that should be included.""",

        "sp1_nc.md": """# Special Content NC

This content should be excluded by default."""
    }

    for filename, content in files_content.items():
        with open(os.path.join(temp_dir, filename), 'w', encoding='utf-8') as f:
            f.write(content)

    yield temp_dir

    # Cleanup
    shutil.rmtree(temp_dir)


@pytest.fixture
def large_corpus_folder():
    """Create a temporary folder with a large corpus for stress testing."""
    temp_dir = tempfile.mkdtemp()

    # Create 50 chapter files
    for i in range(50):
        content = f"""# Chapter {i+1}: Chapter Title {i+1}

This is the content of chapter {i+1}. It contains various text elements.

"Dialogue from character {i+1}," said the protagonist.

The scene continued with more description and action.

---

## Characters in Chapter {i+1}
- Protagonist: Main character
- Antagonist: Opposing force
- Supporting: Helper character

---

## Chapter {i+1} Content

The story progresses through various events and developments.
Multiple paragraphs of content to test chunking algorithms.
This ensures proper text segmentation and processing."""
        with open(os.path.join(temp_dir, f"chapter{i+1:02d}.md"), 'w', encoding='utf-8') as f:
            f.write(content)

    yield temp_dir

    # Cleanup
    shutil.rmtree(temp_dir)


@pytest.fixture
def corpus_index_request(sample_corpus_folder):
    """Sample corpus index request."""
    return CorpusIndexRequest(
        folder_path=sample_corpus_folder,
        exclude_nc=True
    )


@pytest.fixture
def large_corpus_index_request(large_corpus_folder):
    """Sample large corpus index request for stress testing."""
    return CorpusIndexRequest(
        folder_path=large_corpus_folder,
        exclude_nc=True
    )


@pytest.fixture
def bootstrap_request():
    """Sample bootstrap project request."""
    return BootstrapProjectRequest(
        corpus_id="test_corpus_123",
        preset_id="all-folder",
        project_title="Test Novel",
        project_prompt="A fantasy adventure with magic and dragons",
        chapter_count=10
    )


@pytest.fixture
def generate_chapter_request():
    """Sample generate chapter request."""
    return GenerateChapterRequest(
        project_id="test_project_123",
        chapter_order=1,
        temperature=0.7,
        max_tokens=1000
    )


@pytest.fixture
def setup_test_corpus(async_client: TestClient, sample_corpus_folder):
    """Fixture that creates and returns a test corpus."""
    response = async_client.post("/corpus/index", json={
        "folder_path": sample_corpus_folder,
        "exclude_nc": True
    })
    assert response.status_code == 200
    data = response.json()
    return data["corpus_id"]


@pytest.fixture
def setup_test_project(async_client: TestClient, setup_test_corpus):
    """Fixture that creates and returns a test project."""
    corpus_id = setup_test_corpus

    response = async_client.post("/projects/bootstrap-from-corpus", json={
        "corpus_id": corpus_id,
        "preset_id": "all-folder",
        "project_title": "Async Test Project",
        "project_prompt": "A test project for async operations",
        "chapter_count": 5
    })
    assert response.status_code == 200
    data = response.json()
    return data


@pytest.fixture
def sample_project(async_client: TestClient, sample_corpus_folder):
    """Create a sample project for testing."""
    # First create corpus
    corpus_response = async_client.post("/corpus/index", json={
        "folder_path": sample_corpus_folder,
        "exclude_nc": True
    })
    assert corpus_response.status_code == 200
    corpus_data = corpus_response.json()

    # Then create project
    project_response = async_client.post("/projects/bootstrap-from-corpus", json={
        "corpus_id": corpus_data["corpus_id"],
        "preset_id": "all-folder",
        "project_title": "Sample Test Project",
        "project_prompt": "A sample project for comprehensive testing",
        "chapter_count": 10
    })
    assert project_response.status_code == 200
    project_data = project_response.json()
    return project_data