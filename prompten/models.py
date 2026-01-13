from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


DocType = Literal["chapter", "outline", "agent", "sp", "unknown"]
SceneType = Literal["dialogue", "narration", "mixed"]


class CorpusIndexRequest(BaseModel):
    folder_path: str
    exclude_nc: bool = True


class CorpusIndexResponse(BaseModel):
    corpus_id: str
    indexed_files: int
    indexed_chunks: int
    excluded_files: int


class Preset(BaseModel):
    preset_id: str
    description: str
    include_doc_types: List[DocType] = Field(default_factory=list)
    include_scene_types: List[SceneType] = Field(default_factory=list)
    chapter_no_min: Optional[int] = None
    chapter_no_max: Optional[int] = None
    exclude_nc: bool = True


class CreatePresetRequest(BaseModel):
    preset: Preset


class BootstrapProjectRequest(BaseModel):
    corpus_id: str
    preset_id: str
    project_title: str
    project_prompt: Optional[str] = None
    chapter_count: int = 30


class BootstrapProjectResponse(BaseModel):
    project_id: str
    corpus_id: str
    preset_id: str
    project_title: str
    style_profile: Dict[str, Any]
    chapters: List[Dict[str, Any]]


class GenerateChapterRequest(BaseModel):
    project_id: str
    chapter_order: int = Field(ge=1)
    chapter_title: Optional[str] = None
    chapter_summary: Optional[str] = None
    target_words: int = Field(default=1500, ge=200, le=20000)


class GenerateChapterResponse(BaseModel):
    project_id: str
    chapter_order: int
    prompt: str
    mock_draft: str
    anti_copy: Dict[str, Any]


class WorldSetting(BaseModel):
    world_id: str
    project_id: str
    description: str
    rules: List[str] = Field(default_factory=list)
    cultural_notes: Optional[str] = None
    geography: Optional[str] = None


class CharacterProfile(BaseModel):
    character_id: str
    project_id: str
    name: str
    role: str
    description: str
    personality: Optional[str] = None
    backstory: Optional[str] = None
    relationships: Dict[str, str] = Field(default_factory=dict)


class WritingRule(BaseModel):
    rule_id: str
    project_id: str
    description: str
    category: Optional[str] = "General"
    severity: Literal["Strict", "Guideline"] = "Guideline"

