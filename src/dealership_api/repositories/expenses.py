from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from dealership_api.models import PreparationExpense, Car


class ExpenseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def add(self, expense: PreparationExpense) -> None:
        self.session.add(expense)

    async def get_by_car_id(self, car_id: int) -> Sequence[PreparationExpense]:
        stmt = (select(PreparationExpense).where(PreparationExpense.car_id==car_id)
                .order_by(PreparationExpense.created_at.desc(), PreparationExpense.id.desc()))

        result = await self.session.execute(stmt)

        return result.scalars().all()