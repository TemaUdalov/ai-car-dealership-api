import math

from google.genai import types
from google.genai.client import AsyncClient


class EmbeddingService:
    def __init__(
            self,
            client: AsyncClient,
            model: str
    ) -> None:
        self.client = client
        self.model = model

    async def _embed(
            self,
            texts: list[str],
            task_type: str
    ) -> list[list[float]]:

        if not texts:
            return []

        response = await self.client.models.embed_content(
            model=self.model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=2048
            )
        )

        embeddings = [
            self._normalize(item.values)
            for item in (response.embeddings or [])
            if item.values is not None
        ]

        if len(embeddings) != len(texts):
            raise RuntimeError("Unexpected embedding count")

        return embeddings

    async def embed_documents(
            self,
            texts: list[str]
    ) -> list[list[float]]:
        return await self._embed(
            texts,
            task_type="RETRIEVAL_DOCUMENT"
        )

    async def embed_query(self, query: str) -> list[float]:
        embeddings = await self._embed(
            [query],
            task_type="RETRIEVAL_QUERY"
        )

        return embeddings[0]

    @staticmethod
    def _normalize(vector: list[float]) -> list[float]:
        norm = math.sqrt(sum(value ** 2 for value in vector))

        if norm == 0:
            raise ValueError("Zero embedding vector")

        return [value / norm for value in vector]