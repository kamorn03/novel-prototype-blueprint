import pytest
from prompten.anti_copy import similarity, anti_copy_check
from prompten.storage import CorpusChunk


class TestSimilarity:
    """Test the similarity function using TDD approach"""

    def test_identical_strings(self):
        """Test that identical strings have similarity 1.0"""
        text = "The quick brown fox jumps over the lazy dog"
        assert similarity(text, text) == 1.0

    def test_completely_different_strings(self):
        """Test that completely different strings have low similarity"""
        text1 = "The quick brown fox"
        text2 = "Hello world programming"
        sim = similarity(text1, text2)
        assert sim < 0.5  # Should be quite low

    def test_case_insensitive_similarity(self):
        """Test that similarity is case insensitive"""
        text1 = "The Quick Brown Fox"
        text2 = "the quick brown fox"
        sim = similarity(text1, text2)
        assert sim == 1.0  # Should be identical when case-insensitive


class TestAntiCopyCheck:
    """Test the anti_copy_check function"""

    @pytest.fixture
    def sample_chunks(self):
        """Create sample corpus chunks for testing"""
        return [
            CorpusChunk(
                text="The hero entered the dark forest, his heart pounding with fear.",
                source_path="chapter1.txt",
                doc_type="chapter",
                scene_type="dialogue",
                chapter_no=1,
                rating_hint="suspense"
            ),
            CorpusChunk(
                text="She smiled at him, her eyes sparkling in the moonlight.",
                source_path="chapter2.txt",
                doc_type="chapter",
                scene_type="dialogue",
                chapter_no=2,
                rating_hint="romantic"
            ),
            CorpusChunk(
                text="The battle raged on, swords clashing and shields breaking.",
                source_path="chapter3.txt",
                doc_type="chapter",
                scene_type="dialogue",
                chapter_no=3,
                rating_hint="action"
            )
        ]

    def test_passes_with_dissimilar_text(self, sample_chunks):
        """Test that dissimilar text passes the check"""
        draft = "In the quiet library, she opened an ancient book."
        result = anti_copy_check(draft, sample_chunks, threshold=0.5, k=2)

        assert result["passed"] is True
        assert result["max_similarity"] < 0.5
        assert result["action"] == "accept"
        assert len(result["top_matches"]) == 2

    def test_fails_with_similar_text(self, sample_chunks):
        """Test that similar text fails the check"""
        # Create draft very similar to first chunk
        draft = "The hero walked into the dark forest, his heart beating with fear."
        result = anti_copy_check(draft, sample_chunks, threshold=0.5, k=2)

        assert result["passed"] is False
        assert result["max_similarity"] >= 0.5
        assert result["action"] == "rewrite"

    def test_empty_corpus(self):
        """Test behavior with empty corpus"""
        draft = "Some random text"
        result = anti_copy_check(draft, [], threshold=0.5, k=2)

        assert result["passed"] is True
        assert result["max_similarity"] == 0.0
        assert result["action"] == "accept"
        assert len(result["top_matches"]) == 0

    def test_custom_parameters(self, sample_chunks):
        """Test with custom threshold and k values"""
        draft = "The hero entered the dark forest."
        result = anti_copy_check(draft, sample_chunks, threshold=0.8, k=1)

        assert result["threshold"] == 0.8
        assert len(result["top_matches"]) == 1

    def test_result_structure(self, sample_chunks):
        """Test that result has correct structure"""
        draft = "Test draft"
        result = anti_copy_check(draft, sample_chunks, threshold=0.5, k=2)

        required_keys = ["threshold", "max_similarity", "passed", "top_matches", "action"]
        for key in required_keys:
            assert key in result

        # Check top_matches structure
        for match in result["top_matches"]:
            required_match_keys = ["similarity", "source_path", "doc_type", "scene_type"]
            for match_key in required_match_keys:
                assert match_key in match

    def test_anti_copy_with_partial_matches(self, sample_chunks):
        """Test anti-copy with partial text matches."""
        # Create draft with some matching phrases but overall different
        draft = "The brave warrior entered the mysterious cave, feeling nervous."
        result = anti_copy_check(draft, sample_chunks, threshold=0.6, k=3)

        # Should pass if similarity is below threshold
        assert isinstance(result["passed"], bool)
        assert result["max_similarity"] >= 0.0
        assert result["max_similarity"] <= 1.0

    def test_anti_copy_threshold_boundary(self, sample_chunks):
        """Test anti-copy at threshold boundaries."""
        # Test with text that should have moderate similarity
        draft = "The brave hero walked into the dark woods, feeling scared."
        result = anti_copy_check(draft, sample_chunks, threshold=0.5, k=2)

        # Should have some similarity but not extreme
        assert result["max_similarity"] > 0.0
        assert result["max_similarity"] < 1.0
        # The exact value depends on the similarity algorithm

    def test_anti_copy_large_corpus(self):
        """Test anti-copy performance with large corpus."""
        # Create a large corpus
        large_chunks = []
        for i in range(100):
            chunk = CorpusChunk(
                text=f"This is chunk number {i} with some unique content.",
                source_path=f"chapter{i}.txt",
                doc_type="chapter",
                scene_type="narration",
                chapter_no=i % 10,
                rating_hint="neutral"
            )
            large_chunks.append(chunk)

        draft = "A completely different piece of text that shouldn't match."
        result = anti_copy_check(draft, large_chunks, threshold=0.5, k=5)

        # Should handle large corpus efficiently
        assert result["passed"] is True
        assert len(result["top_matches"]) == 5

    def test_anti_copy_unicode_content(self):
        """Test anti-copy with unicode content."""
        unicode_chunks = [
            CorpusChunk(
                text="The naïve café served crème brûlée.",
                source_path="unicode1.txt",
                doc_type="chapter",
                scene_type="narration",
                chapter_no=1,
                rating_hint="neutral"
            ),
            CorpusChunk(
                text="中文 characters and émojis 🚀 should work.",
                source_path="unicode2.txt",
                doc_type="chapter",
                scene_type="dialogue",
                chapter_no=2,
                rating_hint="neutral"
            )
        ]

        draft = "Unicode test: naïve and crème brûlée with 中文."
        result = anti_copy_check(draft, unicode_chunks, threshold=0.8, k=2)

        # Should handle unicode properly
        assert isinstance(result["passed"], bool)
        assert result["max_similarity"] >= 0.0

    def test_anti_copy_empty_draft(self, sample_chunks):
        """Test anti-copy with empty draft."""
        draft = ""
        result = anti_copy_check(draft, sample_chunks, threshold=0.5, k=2)

        # Empty draft should pass (no content to copy)
        assert result["passed"] is True
        assert result["max_similarity"] == 0.0

    def test_anti_copy_very_long_draft(self, sample_chunks):
        """Test anti-copy with very long draft."""
        long_draft = " ".join([f"This is sentence number {i} in a very long draft." for i in range(1000)])
        result = anti_copy_check(long_draft, sample_chunks, threshold=0.5, k=2)

        # Should handle long drafts
        assert isinstance(result["passed"], bool)
        assert result["max_similarity"] >= 0.0
        assert result["max_similarity"] <= 1.0