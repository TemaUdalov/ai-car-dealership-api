from typing import Sequence
from datetime import datetime, UTC
from asyncpg import UniqueViolationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from dealership_api.repositories.cars import CarRepository
from dealership_api.schemas import CarFilters, CarCreate, CarUpdate, CarReplace, CarSale, CarResponse, Page
from dealership_api.models import Car
from dealership_api.exceptions import CarNotFoundError, CarPurchaseNotAllowedError, ActiveVinConflictError, \
    CarNotEditableError, CarNotDeletableError, InvalidCarUpdateError, InvalidCarStatusTransitionError, \
    ListingPriceNotAllowedError, ListingPriceOverflowError, ListingPriceNotSetError, SalePriceNotAllowedError
from dealership_api.pricing import PURCHASE_MARKUP_MULTIPLIER, MAX_MARKET_PRICE_EXCESS, calculate_listing_price,\
    is_listing_price_allowed, is_sale_price_allowed, MAX_MONEY_AMOUNT
from dealership_api.enums import CarStatus


ALLOWED_CAR_TRANSITIONS: dict[CarStatus, set[CarStatus]] = {
    CarStatus.BOUGHT: {
        CarStatus.PREPARING
    },
    CarStatus.PREPARING: {
        CarStatus.ON_SALE,
    },
    CarStatus.ON_SALE: {
        CarStatus.SOLD
    },
    CarStatus.SOLD: set()
}


class CarService:
    def __init__(self, repository: CarRepository, session: AsyncSession) -> None:
        self.repository = repository
        self.session = session

    @staticmethod
    def _ensure_editable(car: Car) -> None:
        if car.status == CarStatus.SOLD:
            raise CarNotEditableError("You can't edit a sold car")

    @staticmethod
    def _ensure_deletable(car: Car) -> None:
        if car.status != CarStatus.BOUGHT:
            raise CarNotDeletableError("Only cars in bought status can be deleted")

    @staticmethod
    def _apply_updates(car: Car, update_data: dict) -> None:
        for field, value in update_data.items():
            setattr(car, field, value)

    @staticmethod
    def _ensure_status_transition(car: Car, new_status: CarStatus) -> None:
        if new_status not in ALLOWED_CAR_TRANSITIONS[car.status]:
            raise InvalidCarStatusTransitionError(f"Cannot change car status from {car.status} to {new_status}")

    async def get_all(self, filters: CarFilters) -> Page[CarResponse]:
        cars = await self.repository.get_all(filters)

        total = await self.repository.count(filters)

        items = [CarResponse.model_validate(car) for car in cars]

        return Page[CarResponse](
            total=total,
            limit=filters.limit,
            offset=filters.offset,
            items=items
        )

    async def get_by_id(self, car_id: int, *, for_update: bool = False) -> Car:
        result = await self.repository.get_by_id(car_id, for_update=for_update)

        if result is None:
            raise CarNotFoundError("Car not found")

        return result

    async def get_with_expenses(self, car_id: int) -> Car:
        result = await self.repository.get_with_expenses(car_id)

        if result is None:
            raise CarNotFoundError("Car not found")

        return result

    async def create(self, car: CarCreate) -> Car:
        purchase_price = car.purchase_price
        market_price = car.market_price

        min_sell_price = purchase_price * PURCHASE_MARKUP_MULTIPLIER

        if min_sell_price > market_price + MAX_MARKET_PRICE_EXCESS:
            raise CarPurchaseNotAllowedError("Car purchase is not allowed")

        new_car = Car(**car.model_dump())

        self.repository.add(new_car)

        try:
            await self.session.commit()
        except IntegrityError as e:
            await self.session.rollback()
            original_error = e.orig.__cause__
            if (isinstance(original_error, UniqueViolationError)
                    and original_error.constraint_name == "uq_cars_active_vin"):
                raise ActiveVinConflictError("An active car with this VIN already exists") from e
            raise

        return new_car

    async def update(self, car_id: int, car: CarUpdate) -> Car:
        curr_car = await self.get_by_id(car_id, for_update=True)

        self._ensure_editable(curr_car)

        update_data = car.model_dump(exclude_unset=True)

        if not update_data or None in update_data.values():
            raise InvalidCarUpdateError("Wrong data for update")

        self._apply_updates(curr_car, update_data)

        await self.session.commit()

        return curr_car

    async def replace(self, car_id: int, car: CarReplace) -> Car:
        curr_car = await self.get_by_id(car_id, for_update=True)

        self._ensure_editable(curr_car)

        replace_data = car.model_dump()

        self._apply_updates(curr_car, replace_data)

        await self.session.commit()

        return curr_car

    async def delete(self, car_id: int) -> None:
        curr_car = await self.get_by_id(car_id, for_update=True)

        self._ensure_deletable(curr_car)

        await self.repository.delete(curr_car)
        await self.session.commit()

    async def start_preparation(self, car_id: int) -> Car:
        curr_car = await self.get_by_id(car_id, for_update=True)

        self._ensure_status_transition(curr_car, CarStatus.PREPARING)

        curr_car.status = CarStatus.PREPARING

        await self.session.commit()

        return curr_car

    async def publish(self, car_id: int) -> Car:
        curr_car = await self.get_by_id(car_id, for_update=True)

        self._ensure_status_transition(curr_car, CarStatus.ON_SALE)

        listing_price = calculate_listing_price(curr_car.purchase_price, curr_car.preparation_cost)

        if not is_listing_price_allowed(listing_price, curr_car.market_price):
            raise ListingPriceNotAllowedError("Listing price is not allowed")

        if listing_price > MAX_MONEY_AMOUNT:
            raise ListingPriceOverflowError("Listing price is too big")

        curr_car.listing_price = listing_price
        curr_car.status = CarStatus.ON_SALE

        await self.session.commit()
        return curr_car

    async def sell(self, car_id: int, sale: CarSale) -> Car:
        curr_car = await self.get_by_id(car_id, for_update=True)

        self._ensure_status_transition(curr_car, CarStatus.SOLD)

        if curr_car.listing_price is None:
            raise ListingPriceNotSetError("There is no listing price for this car")

        if not is_sale_price_allowed(sale.sale_price,
                                     curr_car.listing_price,
                                     curr_car.purchase_price,
                                     curr_car.preparation_cost):
            raise SalePriceNotAllowedError("Sale price is not allowed")

        curr_car.sale_price = sale.sale_price

        curr_car.sold_at = datetime.now(UTC)

        curr_car.status = CarStatus.SOLD

        await self.session.commit()
        return curr_car

