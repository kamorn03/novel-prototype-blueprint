import pytest
from fastapi.testclient import TestClient
import os
import tempfile
import shutil

# Import after setting up environment
os.environ.setdefault("DATABASE_URL", "")  # Force in-memory storage

from main import app
from prompten.models import CorpusIndexRequest, BootstrapProjectRequest, GenerateChapterRequest


@pytest.fixture(scope="session")
def client() -> TestClient:
    """Create a FastAPI TestClient for testing."""
    from main import _load_presets
    _load_presets()  # Manually load presets for testing
    return TestClient(app)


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
def corpus_index_request(sample_corpus_folder):
    """Sample corpus index request."""
    return CorpusIndexRequest(
        folder_path=sample_corpus_folder,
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
        chapter_title="The Awakening",
        chapter_summary="Hero discovers their powers",
        target_words=1500
    )


@pytest.fixture
async def async_client():
    """Create an async FastAPI TestClient for async testing."""
    from httpx import AsyncClient
    from main import _load_presets
    _load_presets()  # Manually load presets for testing

    async with AsyncClient(app=app, base_url="http://testserver") as client:
        yield client