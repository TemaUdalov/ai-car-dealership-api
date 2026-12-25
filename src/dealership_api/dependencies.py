from collections.abc import AsyncIterator, Callable
from typing import Annotated
from google import genai
from openai import AsyncOpenAI
import httpx

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from dealership_api.database import get_checkpoint_dsn
from dealership_api.database import async_session_factory
from dealership_api.enums import UserRole
from dealership_api.exceptions import InvalidAccessTokenError, PermissionDeniedError
from dealership_api.repositories.cars import CarRepository
from dealership_api.repositories.expenses import ExpenseRepository
from dealership_api.repositories.users import UserRepository
from dealership_api.security import decode_access_token
from dealership_api.services.analytics import AnalyticsService
from dealership_api.repositories.analytics import AnalyticsRepository
from dealership_api.services.auth import AuthService
from dealership_api.services.cars import CarService
from dealership_api.services.expenses import ExpenseService
from dealership_api.models import User
from dealership_api.services.users import UserService
from dealership_api.config import settings
from dealership_api.repositories.knowledge import KnowledgeRepository
from dealership_api.services.embeddings import EmbeddingService
from dealership_api.services.rag import RAGService
from dealership_api.ai_tools.cars import create_search_cars_tool
from dealership_api.ai_tools.knowledge import create_search_knowledge_tool
from dealership_api.services.agent import AgentService


async def get_session() -> AsyncIterator[AsyncSession]:
    async with async_session_factory() as session:
        yield session

SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_analytics_service(session: SessionDep) -> AnalyticsService:
    repository = AnalyticsRepository(session)
    service = AnalyticsService(repository)

    return service

AnalyticsServiceDep = Annotated[AnalyticsService, Depends(get_analytics_service)]


async def get_car_service(session: SessionDep) -> CarService:
    repository = CarRepository(session)
    service = CarService(repository, session)

    return service

CarServiceDep = Annotated[CarService, Depends(get_car_service)]


async def get_expense_service(session: SessionDep) -> ExpenseService:
    expense_repository = ExpenseRepository(session)
    car_repository = CarRepository(session)
    service = ExpenseService(car_repository, expense_repository, session)

    return service

ExpenseServiceDep = Annotated[ExpenseService, Depends(get_expense_service)]


async def get_auth_service(session: SessionDep) -> AuthService:
    user_repository = UserRepository(session)
    auth_service = AuthService(user_repository)

    return auth_service

AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


bearer_scheme = HTTPBearer(
    bearerFormat="JWT",
    auto_error=True
)
TokenCredentialsDep = Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]


async def get_current_user(
        credentials: TokenCredentialsDep,
        session: SessionDep
) -> User:
    token = credentials.credentials

    user_id = decode_access_token(token)

    repository = UserRepository(session)

    user = await repository.get_by_id(user_id)

    if user is None or not user.is_active:
        raise InvalidAccessTokenError("Invalid access token")

    return user

CurrentUserDep = Annotated[User, Depends(get_current_user)]


def require_roles(*allowed_roles: UserRole) -> Callable[[User], User]:

    def check_role(user: CurrentUserDep) -> User:
        if user.role not in allowed_roles:
            raise PermissionDeniedError("Insufficient permissions")

        return user

    return check_role


async def get_user_service(session: SessionDep) -> UserService:
    repository = UserRepository(session)
    service = UserService(repository, session)

    return service

UserServiceDep = Annotated[UserService, Depends(get_user_service)]


async def get_rag_service(
    session: SessionDep
) -> AsyncIterator[RAGService]:

    async with genai.Client(
        api_key=settings.gemini_api_key.get_secret_value()
    ).aio as embedding_client:

        with httpx.Client(timeout=30.0) as sync_client:
            async with httpx.AsyncClient(
                timeout=30.0
            ) as async_client:

                llm = ChatOpenAI(
                    model=settings.openrouter_model,
                    api_key=settings.openrouter_api_key,
                    base_url=settings.openrouter_base_url,
                    use_responses_api=False,
                    http_client=sync_client,
                    http_async_client=async_client
                )

                repository = KnowledgeRepository(session)

                embedding_service = EmbeddingService(
                    client=embedding_client,
                    model=settings.gemini_embedding_model
                )

                service = RAGService(
                    repository=repository,
                    embedding_service=embedding_service,
                    llm=llm
                )

                yield service


RAGServiceDep = Annotated[
    RAGService,
    Depends(get_rag_service)
]



async def get_checkpointer() -> AsyncIterator[AsyncPostgresSaver]:
    async with AsyncPostgresSaver.from_conn_string(
        get_checkpoint_dsn()
    ) as checkpointer:
        yield checkpointer

CheckPointerDep = Annotated[
    AsyncPostgresSaver,
    Depends(get_checkpointer)
]



async def get_agent_service(
        rag_service: RAGServiceDep,
        car_service: CarServiceDep,
        checkpointer: CheckPointerDep
) -> AgentService:

    tools = [
        create_search_cars_tool(car_service),
        create_search_knowledge_tool(rag_service)
    ]

    return AgentService(
        llm=rag_service.llm,
        tools=tools,
        checkpointer=checkpointer
    )


AgentServiceDep = Annotated[
    AgentService,
    Depends(get_agent_service)
]


