from __future__ import annotations

from uuid import uuid4

from fastapi import FastAPI, HTTPException

from models import (
    BootstrapProjectRequest,
    BootstrapProjectResponse,
    CorpusIndexRequest,
    CorpusIndexResponse,
    CreatePresetRequest,
    GenerateChapterRequest,
    GenerateChapterResponse,
    Preset,
)
from storage import CORPORA, PRESETS, PROJECTS, Corpus, Project

from corpus_indexer import index_corpus
from presets import built_in_presets
from retriever import sample_style_examples
from style_profile import build_style_profile
from prompt_composer import compose_chapter_prompt
from anti_copy import anti_copy_check
from mock_model import generate_mock_draft


app = FastAPI(title="Prompten Prototype 01", version="0.1.0")


@app.on_event("startup")
def _load_presets() -> None:
    PRESETS.update(built_in_presets())


@app.get("/presets")
def list_presets():
    return {
        "count": len(PRESETS),
        "presets": [
            {"preset_id": k, **v}
            for k, v in PRESETS.items()
        ],
    }


@app.post("/presets/custom")
def create_preset(req: CreatePresetRequest):
    p: Preset = req.preset
    PRESETS[p.preset_id] = p.model_dump()
    return {"status": "ok", "preset_id": p.preset_id}


@app.post("/corpus/index", response_model=CorpusIndexResponse)
def corpus_index(req: CorpusIndexRequest):
    chunks, indexed_files, excluded_files = index_corpus(req.folder_path, exclude_nc=req.exclude_nc)

    corpus_id = uuid4().hex
    CORPORA[corpus_id] = Corpus(corpus_id=corpus_id, folder_path=req.folder_path, chunks=chunks)

    return CorpusIndexResponse(
        corpus_id=corpus_id,
        indexed_files=indexed_files,
        indexed_chunks=len(chunks),
        excluded_files=excluded_files,
    )


@app.post("/projects/bootstrap-from-corpus", response_model=BootstrapProjectResponse)
def bootstrap_from_corpus(req: BootstrapProjectRequest):
    corpus = CORPORA.get(req.corpus_id)
    if not corpus:
        raise HTTPException(status_code=404, detail="corpus not found")

    preset = PRESETS.get(req.preset_id)
    if not preset:
        raise HTTPException(status_code=404, detail="preset not found")

    examples = sample_style_examples(corpus, preset, k=30)
    style_profile = build_style_profile(examples)

    project_id = uuid4().hex
    prompt = req.project_prompt or ""

    PROJECTS[project_id] = Project(
        project_id=project_id,
        corpus_id=req.corpus_id,
        preset_id=req.preset_id,
        title=req.project_title,
        prompt=prompt,
        chapter_count=req.chapter_count,
        style_profile=style_profile,
    )

    return BootstrapProjectResponse(
        project_id=project_id,
        corpus_id=req.corpus_id,
        preset_id=req.preset_id,
        project_title=req.project_title,
        style_profile=style_profile,
    )


@app.post("/agent/generate-chapter", response_model=GenerateChapterResponse)
def generate_chapter(req: GenerateChapterRequest):
    project = PROJECTS.get(req.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="project not found")

    corpus = CORPORA.get(project.corpus_id)
    if not corpus:
        raise HTTPException(status_code=404, detail="corpus not found")

    preset = PRESETS.get(project.preset_id)
    if not preset:
        raise HTTPException(status_code=404, detail="preset not found")

    style_profile = project.style_profile

    # Retrieve examples
    examples = sample_style_examples(
        corpus,
        preset,
        k=6,
        prefer_scene_type="dialogue",
    )

    prompt = compose_chapter_prompt(
        project=project,
        style_profile=style_profile,
        examples=examples,
        chapter_order=req.chapter_order,
        chapter_title=req.chapter_title,
        chapter_summary=req.chapter_summary,
        target_words=req.target_words,
    )

    # Mock draft (replace with real model call later)
    draft = generate_mock_draft(
        chapter_order=req.chapter_order,
        chapter_title=req.chapter_title,
        chapter_summary=req.chapter_summary,
        style_profile=style_profile,
    )

    anti = anti_copy_check(draft, corpus.chunks, threshold=0.55, k=5)

    return GenerateChapterResponse(
        project_id=req.project_id,
        chapter_order=req.chapter_order,
        prompt=prompt,
        mock_draft=draft,
        anti_copy=anti,
    )
