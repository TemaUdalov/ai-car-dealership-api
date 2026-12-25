from fastapi import APIRouter, Depends
from uuid import uuid4

from dealership_api.dependencies import AgentServiceDep, CurrentUserDep
from dealership_api.schemas import AgentResponse, AgentQuestion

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


@router.post(
    "/agent/ask",
    response_model=AgentResponse
)
async def ask_agent(
        service: AgentServiceDep,
        current_user: CurrentUserDep,
        question: AgentQuestion
) -> AgentResponse:

    conversation_id = question.conversation_id or uuid4()

    return await service.ask(
        question=question.question,
        user_id=current_user.id,
        conversation_id=conversation_id
    )


@router.post("/agent/ask", response_model=AgentResponse)
async def ask_agent(
        service: AgentServiceDep,
        question: AIQuestion
) -> AgentResponse:
    return await service.ask(question.question)