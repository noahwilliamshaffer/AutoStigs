from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List
from ..deps import get_current_user
from ...db.models.user import User
from ...rag.retriever import retrieve_similar

router = APIRouter()


class RAGQuery(BaseModel):
    query: str
    top_k: int = 5


class RAGResult(BaseModel):
    rule_id: str
    title: str
    check_text: str
    score: float


@router.post("/search", response_model=List[RAGResult])
async def rag_search(
    payload: RAGQuery,
    _: User = Depends(get_current_user),
):
    results = await retrieve_similar(payload.query, top_k=payload.top_k)
    return results
