from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel, ConfigDict, Field

from dealership_api.services.rag import RAGService


class SearchKnowledgeArgs(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    query: str = Field(
        min_length=1,
        max_length=2000,
        description="Поисковый запрос по документации Dealership API"
    )
    limit: int = Field(
        default=3,
        ge=1,
        le=5,
        description="Максимальное число фрагментов документации"
    )


def create_search_knowledge_tool(rag_service: RAGService) -> BaseTool:
    @tool(args_schema=SearchKnowledgeArgs)
    async def search_knowledge(query: str, limit: int = 3) -> dict:
        """Найди правила автосалона и описания эндпоинтов в документации.

        Используй для вопросов о статусах, ценообразовании,
        правах сотрудников и порядке выполнения операций.
        """

        chunks = await rag_service.retrieve(question=query, limit=limit)

        return {
            "chunks": [
                {
                    "source": chunk.source,
                    "chunk_index": chunk.chunk_index,
                    "content": chunk.content,
                }
                for chunk in chunks
            ]
        }

    return search_knowledge