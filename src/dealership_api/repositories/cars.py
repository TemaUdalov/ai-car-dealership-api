from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, Select, func
from sqlalchemy.orm import selectinload
from typing import Sequence

from dealership_api.models import Car
from dealership_api.schemas import CarFilters


class CarRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, car_id: int, *, for_update: bool = False) -> Car | None:
        curr_car = await self.session.get(Car, car_id, with_for_update=for_update)

        return curr_car

    async def get_all(self, filters: CarFilters) -> Sequence[Car]:
        column = getattr(Car, filters.sort_by)

        stmt = self._build_filtered_query(filters)

        if filters.sort_order == "asc":
            column = column.asc()
        else:
            column = column.desc()

        if filters.sort_by == "listing_price":
            column = column.nulls_last()

        stmt = stmt.order_by(column)

        if filters.sort_by != "id":
            stmt = stmt.order_by(Car.id.asc())

        stmt = stmt.limit(filters.limit)
        stmt = stmt.offset(filters.offset)

        result = await self.session.execute(stmt)

        return result.scalars().all()

    def _build_filtered_query(self, filters: CarFilters) -> Select:

        stmt = select(Car)

        if filters.brand is not None:
            stmt = stmt.where(Car.brand.icontains(filters.brand, autoescape=True))

        if filters.model is not None:
            stmt = stmt.where(Car.model.icontains(filters.model, autoescape=True))

        if filters.car_status is not None:
            stmt = stmt.where(Car.status == filters.car_status)

        if filters.condition is not None:
            stmt = stmt.where(Car.condition == filters.condition)

        if filters.year is not None:
            stmt = stmt.where(Car.year == filters.year)

        if filters.search is not None:
            stmt = stmt.where(or_(Car.brand.icontains(filters.search, autoescape=True),
                                  Car.model.icontains(filters.search, autoescape=True)))

        if filters.min_price is not None:
            stmt = stmt.where(Car.listing_price >= filters.min_price)
        if filters.max_price is not None:
            stmt = stmt.where(Car.listing_price <= filters.max_price)

        if filters.min_year is not None:
            stmt = stmt.where(Car.year >= filters.min_year)
        if filters.max_year is not None:
            stmt = stmt.where(Car.year <= filters.max_year)

        if filters.min_mileage is not None:
            stmt = stmt.where(Car.mileage >= filters.min_mileage)
        if filters.max_mileage is not None:
            stmt = stmt.where(Car.mileage <= filters.max_mileage)

        return stmt


    async def count(self, filters: CarFilters) -> int:
        stmt = self._build_filtered_query(filters)

        stmt_with_columns = stmt.with_only_columns(func.count(Car.id))

        result = await self.session.execute(stmt_with_columns)

        return result.scalar_one()

    def add(self, car: Car) -> None:
        self.session.add(car)

    async def delete(self, car: Car) -> None:
        await self.session.delete(car)

    async def get_with_expenses(self, car_id: int) -> Car | None:
        stmt = select(Car).where(Car.id==car_id).options(selectinload(Car.expenses))

        result = await self.session.execute(stmt)

        return result.scalar_one_or_none()