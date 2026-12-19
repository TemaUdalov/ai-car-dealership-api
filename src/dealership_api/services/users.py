from typing import Sequence

from asyncpg import UniqueViolationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio

from dealership_api.enums import UserRole
from dealership_api.exceptions import UserNotFoundError, UsernameAlreadyExistsError, InvalidAccessTokenError, \
    PermissionDeniedError, SelfModificationError
from dealership_api.repositories.users import UserRepository
from dealership_api.models import User
from dealership_api.schemas import UserCreate
from dealership_api.security import hash_password


class UserService:
    def __init__(self, repository: UserRepository, session: AsyncSession) -> None:
        self.repository = repository
        self.session = session

    async def get_by_id(self, user_id: int) -> User:
        user = await self.repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundError("User not found")

        return user

    async def get_all(self) -> Sequence[User]:
        return await self.repository.get_all()


    async def create(self, user: UserCreate) -> User:
        password = user.password.get_secret_value()

        password_hash = await asyncio.to_thread(
            hash_password,
            password
        )

        new_user = User(
            username=user.username,
            full_name=user.full_name,
            password_hash=password_hash,
            role=user.role
        )

        self.repository.add(new_user)

        try:
            await self.session.commit()

        except IntegrityError as e:
            await self.session.rollback()

            original_error = e.orig.__cause__
            if isinstance(original_error, UniqueViolationError) and original_error.constraint_name == "users_username_key":
                raise UsernameAlreadyExistsError("User with this username already exists")
            raise

        return new_user


    async def _get_target_for_update(self,
                                     actor_id: int,
                                     target_id: int) -> User:
        users = await self.repository.get_for_update([actor_id, target_id])

        actor = users.get(actor_id)
        target = users.get(target_id)

        if actor is None or not actor.is_active:
            raise InvalidAccessTokenError("Invalid access token")

        if actor.role != UserRole.ADMIN:
            raise PermissionDeniedError("Insufficient permissions")

        if actor_id == target_id:
            raise SelfModificationError("You cannot modify your own account")

        if target is None:
            raise UserNotFoundError("User not found")

        return target


    async def update_role(self, actor_id: int, target_id: int, role: UserRole) -> User:
        target = await self._get_target_for_update(actor_id, target_id)

        target.role = role

        await self.session.commit()

        return target


    async def update_active(self, actor_id: int, target_id: int, is_active: bool) -> User:
        target = await self._get_target_for_update(actor_id, target_id)

        target.is_active = is_active

        await self.session.commit()

        return target