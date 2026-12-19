from sqlalchemy.ext.asyncio import AsyncSession
from typing import Sequence

from dealership_api.exceptions import CarNotFoundError, ExpenseNotAllowedError, PreparationCostOverflowError
from dealership_api.repositories.cars import CarRepository
from dealership_api.repositories.expenses import ExpenseRepository
from dealership_api.models import Car, PreparationExpense
from dealership_api.schemas import ExpenseCreate
from dealership_api.enums import CarStatus
from dealership_api.pricing import MAX_MONEY_AMOUNT


class ExpenseService:
    def __init__(self,
                 car_repository: CarRepository,
                 expense_repository: ExpenseRepository,
                 session: AsyncSession) -> None:
        self.car_repository = car_repository
        self.expense_repository = expense_repository
        self.session = session

    async def _get_car(self, car_id: int, *, for_update: bool = False) -> Car:
        result = await self.car_repository.get_by_id(car_id, for_update=for_update)

        if result is None:
            raise CarNotFoundError("Car not found")

        return result

    async def get_all(self, car_id: int) -> Sequence[PreparationExpense]:
        await self._get_car(car_id)

        return await self.expense_repository.get_by_car_id(car_id)

    async def create(self, car_id: int, expense: ExpenseCreate) -> PreparationExpense:
        curr_car = await self._get_car(car_id, for_update=True)

        if curr_car.status != CarStatus.PREPARING:
            raise ExpenseNotAllowedError(f"Car's status is not {CarStatus.PREPARING}")

        new_preparation_cost = curr_car.preparation_cost + expense.amount

        if new_preparation_cost > MAX_MONEY_AMOUNT:
            raise PreparationCostOverflowError("Preparation cost is too big")

        new_expense = PreparationExpense(
            car_id=car_id,
            **expense.model_dump()
        )

        self.expense_repository.add(new_expense)

        curr_car.preparation_cost = new_preparation_cost

        await self.session.commit()

        return new_expense