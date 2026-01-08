from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class CorpusChunk:
    text: str
    source_path: str
    doc_type: str
    scene_type: str
    chapter_no: Optional[int]
    rating_hint: str


@dataclass
class Chapter:
    order: int
    title: str
    summary: str
    generated: bool = False
    content: Optional[str] = None


@dataclass
class Corpus:
    corpus_id: str
    folder_path: str
    chunks: List[CorpusChunk] = field(default_factory=list)


@dataclass
class Project:
    project_id: str
    corpus_id: str
    preset_id: str
    title: str
    prompt: str
    chapter_count: int
    style_profile: Dict[str, Any]
    chapters: List[Chapter] = field(default_factory=list)


CORPORA: Dict[str, Corpus] = {}
PRESETS: Dict[str, Dict[str, Any]] = {}
PROJECTS: Dict[str, Project] = {}
