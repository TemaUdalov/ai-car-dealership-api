from typing import Sequence

from fastapi import APIRouter, Depends, status

from dealership_api.dependencies import require_roles
from dealership_api.enums import UserRole
from dealership_api.schemas import UserResponse, UserCreate, UserRoleUpdate, UserActiveUpdate
from dealership_api.dependencies import UserServiceDep, CurrentUserDep
from dealership_api.models import User

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(require_roles(UserRole.ADMIN))]
)


@router.get("", response_model=list[UserResponse])
async def get_users(service: UserServiceDep) -> Sequence[User]:
    return await service.get_all()


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(service: UserServiceDep, user_id: int) -> User:
    return await service.get_by_id(user_id)


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def add_user(service: UserServiceDep, user: UserCreate) -> User:
    return await service.create(user)


@router.patch("/{user_id}/role", response_model=UserResponse)
async def update_role(service: UserServiceDep,
                      current_user: CurrentUserDep,
                      user_id: int,
                      role_data: UserRoleUpdate) -> User:
    return await service.update_role(current_user.id, user_id, role_data.role)


@router.patch("/{user_id}/active", response_model=UserResponse)
async def update_active(service: UserServiceDep,
                        current_user: CurrentUserDep,
                        user_id: int,
                        active_data: UserActiveUpdate) -> User:
    return await service.update_active(current_user.id, user_id, active_data.is_active)