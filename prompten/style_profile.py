from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from .storage import CorpusChunk


_COMMON_THAI_PRONOUNS = [
    "กู", "มึง", "เรา", "ฉัน", "ผม", "หนู", "พี่", "ค่ะ", "คะ", "วะ", "ครับ",
]


def build_style_profile(chunks: List[CorpusChunk]) -> Dict[str, Any]:
    text = "\n".join(c.text for c in chunks[:500])

    counts = Counter()
    for p in _COMMON_THAI_PRONOUNS:
        counts[p] = text.count(p)

    top_markers = [k for k, _v in counts.most_common(8) if counts[k] > 0]

    # simple voice hints
    voice = []
    if counts["ค่ะ"] + counts["คะ"] > counts["วะ"] + counts["กู"]:
        voice.append("ใช้ภาษาค่อนข้างสุภาพ/มีคำลงท้าย")
    if counts["วะ"] + counts["กู"] + counts["มึง"] > 0:
        voice.append("มีบทสนทนาแบบกันเองปนอยู่")

    return {
        "top_markers": top_markers,
        "marker_counts": dict(counts),
        "voice_hints": voice,
        "format": {
            "chapter_template": [
                "# Chapter {n}: {title}",
                "---",
                "## ตัวละครหลัก",
                "(เขียนตัวละครหลักของเรื่องใหม่นี้)",
                "---",
                "## บทที่ {n}",
                "(เริ่มเขียนเนื้อเรื่อง)",
            ]
        },
        "constraints": {
            "no_copy": True,
            "exclude_nc_default": True,
        },
    }
