from __future__ import annotations

from typing import Any, Dict, List

from .storage import CorpusChunk, Project


def compose_chapter_prompt(
    *,
    project: Project,
    style_profile: Dict[str, Any],
    examples: List[CorpusChunk],
    chapter_order: int,
    chapter_title: str,
    chapter_summary: str,
    target_words: int,
) -> str:
    markers = style_profile.get("top_markers") or []
    voice_hints = style_profile.get("voice_hints") or []

    example_block = "\n\n".join(
        f"[EXAMPLE {i+1} | {c.doc_type}/{c.scene_type} | {c.source_path}]\n{c.text}" for i, c in enumerate(examples)
    )

    rules = [
        "- เขียนเป็นภาษาไทย",
        "- ห้ามคัดลอกถ้อยคำ/ประโยค/พล็อต/เหตุการณ์จากตัวอย่างด้านล่างโดยเด็ดขาด",
        "- ห้ามใช้ชื่อตัวละคร/สถานที่เดิมจาก corpus (ให้สร้างใหม่ทั้งหมด)",
        "- เลียนเฉพาะโทน วิธีเล่า การสื่ออารมณ์ และรูปแบบภาษา",
        "- รักษาความลื่นไหลของบทสนทนาและการบรรยายอารมณ์",
        f"- ความยาวเป้าหมายประมาณ {target_words} คำ",
        "- Output format ต้องเป็นตาม template ที่กำหนด",
    ]

    template = "\n".join(style_profile.get("format", {}).get("chapter_template", []))

    return "\n".join(
        [
            "# TASK: Write a new chapter with borrowed style (no copying)",
            "",
            "## Project intent (user prompt)",
            project.prompt or "(no prompt provided)",
            "",
            "## Style profile",
            f"- common markers: {', '.join(markers) if markers else '-'}",
            *[f"- hint: {h}" for h in voice_hints],
            "",
            "## Chapter requirement",
            f"- Chapter: {chapter_order}",
            f"- Title: {chapter_title}",
            f"- Summary: {chapter_summary}",
            "",
            "## Rules",
            *rules,
            "",
            "## Output template (must follow)",
            template.replace("{n}", str(chapter_order)).replace("{title}", chapter_title),
            "",
            "## Style examples (for tone only; DO NOT COPY)",
            example_block or "(no examples)",
        ]
    )
