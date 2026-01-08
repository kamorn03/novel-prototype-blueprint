from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any, Dict, List, Tuple

from .storage import CorpusChunk


def similarity(a: str, b: str) -> float:
    # simple baseline; production should use embedding + ngram overlap
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def anti_copy_check(draft: str, corpus_chunks: List[CorpusChunk], *, threshold: float = 0.55, k: int = 5) -> Dict[str, Any]:
    scored: List[Tuple[float, CorpusChunk]] = []
    for c in corpus_chunks:
        s = similarity(draft[:4000], c.text[:4000])
        scored.append((s, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:k]

    max_sim = top[0][0] if top else 0.0
    return {
        "threshold": threshold,
        "max_similarity": max_sim,
        "passed": max_sim < threshold,
        "top_matches": [
            {
                "similarity": float(s),
                "source_path": c.source_path,
                "doc_type": c.doc_type,
                "scene_type": c.scene_type,
            }
            for s, c in top
        ],
        "action": "accept" if max_sim < threshold else "rewrite",
    }
