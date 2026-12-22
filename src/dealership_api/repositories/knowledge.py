from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import Sequence

from dealership_api.models import KnowledgeChunk


class KnowledgeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def add_all(self, chunks: list[KnowledgeChunk]) -> None:
        self.session.add_all(chunks)

    async def delete_by_source(self, source: str) -> None:
        stmt = delete(KnowledgeChunk).where(KnowledgeChunk.source == source)

        await self.session.execute(stmt)

    async def search(self,
                     query_embedding: list[float],
                     embedding_model: str,
                     limit: int = 3) -> Sequence[KnowledgeChunk]:

        distance = KnowledgeChunk.embedding.cosine_distance(
            query_embedding
        )

        stmt = (
            select(KnowledgeChunk)
            .where(KnowledgeChunk.embedding_model == embedding_model)
            .order_by(distance, KnowledgeChunk.id)
            .limit(limit)
        )

        result = await self.session.execute(stmt)

        return result.scalars().all()