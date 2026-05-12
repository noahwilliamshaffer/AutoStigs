"""
pgvector similarity retriever. Finds STIG rules similar to a query
using cosine similarity over the finding_embeddings table.
"""
from __future__ import annotations
from typing import List
from sqlalchemy import text
from ..db.session import AsyncSessionLocal
from .embedder import embed_text


async def retrieve_similar(query: str, top_k: int = 5) -> List[dict]:
    """
    Embed the query and return the top_k most similar STIG findings
    from the pgvector store.
    """
    query_vector = await embed_text(query)
    vector_str = f"[{','.join(str(v) for v in query_vector)}]"

    sql = text("""
        SELECT
            rule_id,
            title,
            check_text,
            1 - (embedding <=> :vec::vector) AS score
        FROM finding_embeddings
        ORDER BY embedding <=> :vec::vector
        LIMIT :k
    """)

    async with AsyncSessionLocal() as session:
        result = await session.execute(sql, {"vec": vector_str, "k": top_k})
        rows = result.fetchall()

    return [
        {
            "rule_id": r.rule_id,
            "title": r.title,
            "check_text": r.check_text,
            "score": float(r.score),
        }
        for r in rows
    ]


async def store_embedding(rule_id: str, title: str, check_text: str, embedding: List[float]) -> None:
    """Insert or update a finding embedding in the pgvector table."""
    vector_str = f"[{','.join(str(v) for v in embedding)}]"
    sql = text("""
        INSERT INTO finding_embeddings (rule_id, title, check_text, embedding)
        VALUES (:rule_id, :title, :check_text, :vec::vector)
        ON CONFLICT (rule_id) DO UPDATE
        SET embedding = EXCLUDED.embedding, check_text = EXCLUDED.check_text
    """)
    async with AsyncSessionLocal() as session:
        await session.execute(sql, {
            "rule_id": rule_id,
            "title": title,
            "check_text": check_text,
            "vec": vector_str,
        })
        await session.commit()
