from __future__ import annotations

from typing import Any, Dict


def built_in_presets() -> Dict[str, Dict[str, Any]]:
    return {
        "all-folder": {
            "description": "เลียนสไตล์รวมทั้งโฟลเดอร์ (chapter+outline+agent) และตัด nc ออก",
            "include_doc_types": ["chapter", "outline", "agent"],
            "include_scene_types": [],
            "chapter_no_min": None,
            "chapter_no_max": None,
            "exclude_nc": True,
        },
        "opening-arc": {
            "description": "เลียนช่วงเปิดเรื่อง chapter 1-5 (ตัด nc ออก)",
            "include_doc_types": ["chapter"],
            "include_scene_types": [],
            "chapter_no_min": 1,
            "chapter_no_max": 5,
            "exclude_nc": True,
        },
        "dialogue-voice": {
            "description": "โฟกัสคำพูด/สรรพนาม (scene_type=dialogue, ตัด nc ออก)",
            "include_doc_types": ["chapter"],
            "include_scene_types": ["dialogue"],
            "chapter_no_min": None,
            "chapter_no_max": None,
            "exclude_nc": True,
        },
    }
