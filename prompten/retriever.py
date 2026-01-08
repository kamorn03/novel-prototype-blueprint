from __future__ import annotations

import random
from typing import Any, Dict, List

from .storage import Corpus, CorpusChunk


def _match_preset(chunk: CorpusChunk, preset: Dict[str, Any]) -> bool:
    if preset.get("exclude_nc") and chunk.rating_hint == "nc":
        return False

    inc_doc = preset.get("include_doc_types") or []
    if inc_doc and chunk.doc_type not in inc_doc:
        return False

    inc_scene = preset.get("include_scene_types") or []
    if inc_scene and chunk.scene_type not in inc_scene:
        return False

    cmin = preset.get("chapter_no_min")
    cmax = preset.get("chapter_no_max")
    if (cmin is not None or cmax is not None) and chunk.chapter_no is None:
        return False
    if cmin is not None and (chunk.chapter_no or 0) < cmin:
        return False
    if cmax is not None and (chunk.chapter_no or 0) > cmax:
        return False

    return True


def sample_style_examples(
    corpus: Corpus,
    preset: Dict[str, Any],
    *,
    k: int = 6,
    prefer_scene_type: str | None = None,
) -> List[CorpusChunk]:
    pool = [c for c in corpus.chunks if _match_preset(c, preset)]

    if prefer_scene_type:
        preferred = [c for c in pool if c.scene_type == prefer_scene_type]
        if len(preferred) >= max(2, k // 2):
            pool = preferred + [c for c in pool if c.scene_type != prefer_scene_type]

    if not pool:
        return []

    if len(pool) <= k:
        return pool

    return random.sample(pool, k)
