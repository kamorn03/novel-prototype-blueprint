from __future__ import annotations

import os
import re
from typing import Iterable, List, Optional, Tuple

from .storage import CorpusChunk


_CHAPTER_RE = re.compile(r"chapter(\d+)", re.IGNORECASE)
_SP_RE = re.compile(r"sp(\d+)", re.IGNORECASE)


def _classify_doc_type(rel_path: str) -> str:
    p = rel_path.replace("\\", "/").lower()
    name = os.path.basename(p)

    if "/agents/" in p:
        return "agent"
    if "outline" in name:
        return "outline"
    if _CHAPTER_RE.search(name):
        return "chapter"
    if _SP_RE.search(name):
        return "sp"
    return "unknown"


def _extract_chapter_no(filename: str) -> Optional[int]:
    m = _CHAPTER_RE.search(filename)
    if not m:
        return None
    try:
        return int(m.group(1))
    except ValueError:
        return None


def _rating_hint(rel_path: str) -> str:
    name = os.path.basename(rel_path).lower()
    if name.startswith("sp") and "_nc" in name:
        return "nc"
    return "normal"


def _scene_type(text: str) -> str:
    # heuristic: dialogue if many quotes
    q = text.count('"')
    if q >= 4:
        return "dialogue"
    if q == 0:
        return "narration"
    return "mixed"


def _chunk_markdown(text: str) -> List[str]:
    # split by blank lines, keep non-empty
    chunks: List[str] = []
    buff: List[str] = []
    for line in text.splitlines():
        if line.strip() == "":
            if buff:
                chunks.append("\n".join(buff).strip())
                buff = []
            continue
        buff.append(line.rstrip())
    if buff:
        chunks.append("\n".join(buff).strip())

    return [c for c in chunks if len(c) >= 40]


def iter_markdown_files(folder_path: str) -> Iterable[Tuple[str, str]]:
    # yields (abs_path, rel_path)
    base = os.path.abspath(folder_path)
    for root, _dirs, files in os.walk(base):
        for fn in files:
            if not fn.lower().endswith(".md"):
                continue
            abs_path = os.path.join(root, fn)
            rel_path = os.path.relpath(abs_path, base)
            yield abs_path, rel_path


def index_corpus(folder_path: str, *, exclude_nc: bool = True) -> Tuple[List[CorpusChunk], int, int]:
    chunks: List[CorpusChunk] = []
    excluded_files = 0
    indexed_files = 0

    for abs_path, rel_path in iter_markdown_files(folder_path):
        name = os.path.basename(rel_path).lower()
        if exclude_nc and name.startswith("sp") and "_nc" in name:
            excluded_files += 1
            continue

        try:
            with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
                raw = f.read()
        except OSError:
            continue

        indexed_files += 1
        doc_type = _classify_doc_type(rel_path)
        chapter_no = _extract_chapter_no(name)
        rating = _rating_hint(rel_path)

        for c in _chunk_markdown(raw):
            chunks.append(
                CorpusChunk(
                    text=c,
                    source_path=rel_path.replace("\\", "/"),
                    doc_type=doc_type,
                    scene_type=_scene_type(c),
                    chapter_no=chapter_no,
                    rating_hint=rating,
                )
            )

    return chunks, indexed_files, excluded_files
