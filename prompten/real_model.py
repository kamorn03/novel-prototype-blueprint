from __future__ import annotations

import os
from typing import Dict

import anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Claude client
client = anthropic.Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))


def generate_chapter_draft(*, chapter_order: int, chapter_title: str, chapter_summary: str, style_profile: Dict, prompt: str) -> str:
    """
    Generate a chapter draft using Claude API based on the composed prompt.
    Falls back to mock generation if API fails.
    """
    try:
        # Create the message for Claude
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4000,
            temperature=0.7,
            system="You are a skilled novelist specializing in creative writing. You excel at adapting writing styles while creating original content.",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Extract the generated content
        generated_content = message.content[0].text if message.content else ""

        # Format the output with chapter header
        formatted_output = f"# Chapter {chapter_order}: {chapter_title}\n\n{generated_content}"

        return formatted_output

    except Exception as e:
        # Log the error and fall back to mock generation
        error_msg = str(e)
        print(f"Claude API error: {error_msg}")
        
        # Fall back to mock generation
        return generate_mock_draft(
            chapter_order=chapter_order,
            chapter_title=chapter_title,
            chapter_summary=chapter_summary,
            style_profile=style_profile,
        )


def generate_mock_draft(*, chapter_order: int, chapter_title: str, chapter_summary: str, style_profile: Dict) -> str:
    """
    Fallback mock implementation for testing when API is not available.
    """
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
            "(นี่คือ mock draft เพื่อสาธิต flow - API ไม่พร้อมใช้งาน)",
            "",
            f"สรุปฉาก: {chapter_summary}",
            "",
            "ถ้าจะใช้งานจริง ให้ตรวจสอบ Claude API key และการเชื่อมต่อ",
        ]
    )