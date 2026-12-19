from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from dealership_api.models import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    async def get_by_username(self, username: str) -> User | None:
        user = await self.session.execute(select(User).where(User.username == username))

        return user.scalar_one_or_none()

    async def get_all(self) -> Sequence[User]:
        users = await self.session.execute(select(User).order_by(User.id.asc()))

        return users.scalars().all()

    def add(self, user: User) -> None:
        self.session.add(user)


    async def get_for_update(self, user_ids: Sequence[int]) -> dict[int, User]:
        stmt = (select(User)
                .where(User.id.in_(user_ids))
                .order_by(User.id)
                .with_for_update()
                .execution_options(populate_existing=True))

        ids_users = await self.session.execute(stmt)

        return {user.id: user for user in ids_users.scalars().all()}
