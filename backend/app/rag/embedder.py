"""
LiteLLM-based embedder. Provider-agnostic: works with OpenAI, Cohere,
Bedrock, or any other backend LiteLLM supports.
"""
from __future__ import annotations
from typing import List
import litellm
from ..core.config import settings


async def embed_text(text: str) -> List[float]:
    """Embed a single text string and return the vector."""
    response = await litellm.aembedding(
        model=settings.embedding_model,
        input=[text],
    )
    return response.data[0]["embedding"]


async def embed_batch(texts: List[str]) -> List[List[float]]:
    """Embed multiple texts in one API call."""
    response = await litellm.aembedding(
        model=settings.embedding_model,
        input=texts,
    )
    return [item["embedding"] for item in response.data]
