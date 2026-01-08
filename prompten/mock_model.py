from __future__ import annotations

from typing import Dict


def generate_mock_draft(*, chapter_order: int, chapter_title: str, chapter_summary: str, style_profile: Dict) -> str:
    # NOTE: This is NOT an LLM call. It just returns a placeholder draft in the required format.
    return "\n".join(
        [
            f"# Chapter {chapter_order}: {chapter_title}",
            "",
            "---",
            "",
            "## ตัวละครหลัก",
            "",
            "- (ตัวเอก): (สร้างใหม่) — (อายุ 20+ ถ้าต้องการโทนมหาลัย)",
            "- (ตัวรอง): (สร้างใหม่)",
            "",
            "---",
            "",
            f"## บทที่ {chapter_order}",
            "",
            "(นี่คือ mock draft เพื่อสาธิต flow)",
            "",
            f"สรุปฉาก: {chapter_summary}",
            "",
            "ถ้าจะใช้งานจริง ให้เอา `prompt` ที่ endpoint คืนมาไปเรียก Claude/Ollama ผ่านระบบหลัก แล้วเอา output กลับมาตรวจ anti-copy อีกที",
        ]
    )
