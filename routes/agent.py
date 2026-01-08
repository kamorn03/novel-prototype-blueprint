from fastapi import APIRouter, HTTPException

from prompten.models import GenerateChapterRequest, GenerateChapterResponse
from prompten.retriever import sample_style_examples
from prompten.prompt_composer import compose_chapter_prompt
from prompten.anti_copy import anti_copy_check
from prompten.real_model import generate_chapter_draft, generate_mock_draft
from database import get_database

router = APIRouter()


@router.post("/agent/generate-chapter", response_model=GenerateChapterResponse)
def generate_chapter(req: GenerateChapterRequest):
    """Generate a chapter using AI"""
    db = get_database()

    project = db.get_project(req.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="project not found")

    if req.chapter_order > len(project.chapters) or req.chapter_order < 1:
        raise HTTPException(status_code=400, detail="invalid chapter order")

    chapter = project.chapters[req.chapter_order - 1]

    # Use provided or blueprint values
    chapter_title = req.chapter_title or chapter.title
    chapter_summary = req.chapter_summary or chapter.summary

    corpus = db.get_corpus(project.corpus_id)
    if not corpus:
        raise HTTPException(status_code=404, detail="corpus not found")

    preset = db.get_preset(project.preset_id)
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
        chapter_title=chapter_title,
        chapter_summary=chapter_summary,
        target_words=req.target_words,
    )

    # Generate draft using Claude API (with fallback to mock)
    try:
        draft = generate_chapter_draft(
            chapter_order=req.chapter_order,
            chapter_title=chapter_title,
            chapter_summary=chapter_summary,
            style_profile=style_profile,
            prompt=prompt,
        )
    except Exception as e:
        # Fallback to mock if API fails
        draft = generate_mock_draft(
            chapter_order=req.chapter_order,
            chapter_title=chapter_title,
            chapter_summary=chapter_summary,
            style_profile=style_profile,
        )

    anti = anti_copy_check(draft, corpus.chunks, threshold=0.55, k=5)

    # Mark chapter as generated and save
    chapter.generated = True
    chapter.content = draft
    db.save_project(project)

    return GenerateChapterResponse(
        project_id=req.project_id,
        chapter_order=req.chapter_order,
        prompt=prompt,
        mock_draft=draft,
        anti_copy=anti,
    )