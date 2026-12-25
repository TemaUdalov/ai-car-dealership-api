from fastapi import APIRouter, Depends

from dealership_api.dependencies import AgentServiceDep
from dealership_api.schemas import AgentResponse

from dealership_api.dependencies import (
    RAGServiceDep,
    get_current_user
)
from dealership_api.schemas import AIQuestion, AIResponse


router = APIRouter(
    prefix="/ai",
    tags=["AI"],
    dependencies=[Depends(get_current_user)]
)


@router.post("/ask", response_model=AIResponse)
async def ask_ai(
        service: RAGServiceDep,
        question: AIQuestion
) -> AIResponse:

    return await service.ask(question.question)


@router.post("/agent/ask", response_model=AgentResponse)
async def ask_agent(
        service: AgentServiceDep,
        question: AIQuestion
) -> AgentResponse:
    return await service.ask(question.question)