from fastapi import APIRouter

from dealership_api.schemas import TokenResponse, UserLogin, UserResponse
from dealership_api.dependencies import AuthServiceDep, CurrentUserDep
from dealership_api.models import User

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/login",
             response_model=TokenResponse)
async def login(user: UserLogin, service: AuthServiceDep) -> TokenResponse:
    return await service.login(user)


@router.get("/me", response_model=UserResponse)
async def get_me(user: CurrentUserDep) -> User:
    return user

