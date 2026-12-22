import asyncio
from pathlib import Path

from google import genai

from dealership_api.config import settings
from dealership_api.database import async_session_factory
from dealership_api.models import KnowledgeChunk
from dealership_api.repositories.knowledge import KnowledgeRepository
from dealership_api.services.embeddings import EmbeddingService
from dealership_api.rag.loader import load_knowledge



async def main() -> None:
    path = Path("data/dealership_api_knowledge.md")

    documents = load_knowledge(path)

    texts = [
        f"{doc.metadata.get('section', '')}\n{doc.page_content}"
        for doc in documents
    ]

    if not texts:
        raise ValueError("Knowledge file is empty")

    async with genai.Client(
            api_key=settings.gemini_api_key.get_secret_value()
    ).aio as client:

        embedding_service = EmbeddingService(
            client=client,
            model=settings.gemini_embedding_model
        )

        embeddings = await embedding_service.embed_documents(texts)

    chunks = []

    for index, (text, embedding) in enumerate(
        zip(texts, embeddings, strict=True)
    ):
        if len(embedding) != 2048:
            raise ValueError("Invalid embedding dimensions")

        chunk = KnowledgeChunk(
            source=path.name,
            chunk_index=index,
            content=text,
            embedding_model=settings.gemini_embedding_model,
            embedding=embedding
        )

        chunks.append(chunk)


    async with async_session_factory() as session:
        repository = KnowledgeRepository(session)

        async with session.begin():
            await repository.delete_by_source(path.name)
            repository.add_all(chunks)

    print(f"Indexed {len(chunks)} chunks")


if __name__ == "__main__":
    asyncio.run(main())