from typing import TypedDict, NotRequired

from dealership_api.models import KnowledgeChunk


class RAGState(TypedDict):
    question: str
    chunks: NotRequired[list[KnowledgeChunk]]
    answer: NotRequired[str]


