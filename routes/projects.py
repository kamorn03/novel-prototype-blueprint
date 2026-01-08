from uuid import uuid4

from fastapi import APIRouter, HTTPException

from prompten.models import BootstrapProjectRequest, BootstrapProjectResponse
from prompten.storage import Project, Chapter
from prompten.retriever import sample_style_examples
from prompten.style_profile import build_style_profile
from database import get_database

router = APIRouter()


@router.post("/projects/bootstrap-from-corpus", response_model=BootstrapProjectResponse)
def bootstrap_from_corpus(req: BootstrapProjectRequest):
    """Bootstrap a project from a corpus"""
    db = get_database()

    corpus = db.get_corpus(req.corpus_id)
    if not corpus:
        raise HTTPException(status_code=404, detail="corpus not found")

    preset = db.get_preset(req.preset_id)
    if not preset:
        raise HTTPException(status_code=404, detail="preset not found")

    examples = sample_style_examples(corpus, preset, k=30)
    style_profile = build_style_profile(examples)

    project_id = uuid4().hex
    prompt = req.project_prompt or ""

    # Generate chapter blueprints
    chapters = []
    for i in range(1, req.chapter_count + 1):
        chapter_title = f"Chapter {i}: {'Introduction' if i == 1 else f'Development {i-1}' if i < req.chapter_count else 'Conclusion'}"
        chapter_summary = f"This is the summary for chapter {i}. It describes the key events and developments in this part of the story."
        chapters.append(Chapter(order=i, title=chapter_title, summary=chapter_summary))

    project = Project(
        project_id=project_id,
        corpus_id=req.corpus_id,
        preset_id=req.preset_id,
        title=req.project_title,
        prompt=prompt,
        chapter_count=req.chapter_count,
        style_profile=style_profile,
        chapters=chapters,
    )

    # Save to database
    db.save_project(project)

    return BootstrapProjectResponse(
        project_id=project_id,
        corpus_id=req.corpus_id,
        preset_id=req.preset_id,
        project_title=req.project_title,
        style_profile=style_profile,
        chapters=[{"order": c.order, "title": c.title, "summary": c.summary} for c in chapters],
    )