from uuid import uuid4

from fastapi import APIRouter

from prompten.models import CorpusIndexRequest, CorpusIndexResponse
from prompten.corpus_indexer import index_corpus
from prompten.storage import Corpus, CorpusChunk
from database import get_database

router = APIRouter()


@router.post("/corpus/index", response_model=CorpusIndexResponse)
def corpus_index(req: CorpusIndexRequest):
    """Index a corpus from a folder"""
    chunks, indexed_files, excluded_files = index_corpus(req.folder_path, exclude_nc=req.exclude_nc)

    corpus_id = uuid4().hex
    corpus = Corpus(corpus_id=corpus_id, folder_path=req.folder_path, chunks=chunks)

    # Save to database
    db = get_database()
    db.save_corpus(corpus)

    return CorpusIndexResponse(
        corpus_id=corpus_id,
        indexed_files=indexed_files,
        indexed_chunks=len(chunks),
        excluded_files=excluded_files,
    )