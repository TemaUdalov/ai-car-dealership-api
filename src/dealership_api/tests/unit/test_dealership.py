from decimal import Decimal
from unittest.mock import MagicMock, AsyncMock

import pytest
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from dealership_api.pricing import (
    calculate_listing_price,
    is_listing_price_allowed,
    is_sale_price_allowed,
    calculate_profit_margin
)
from dealership_api.schemas import (
    CarFilters,
    CarSale,
    CarResponse,
    Page
)
from dealership_api.enums import CarStatus
from dealership_api.exceptions import (
    CarNotFoundError,
    InvalidCarStatusTransitionError
)
from dealership_api.models import Car
from dealership_api.repositories.cars import CarRepository
from dealership_api.services.cars import CarService
from dealership_api.ai_tools.cars import create_search_cars_tool


# 1. Проверка расчёта цены автомобиля

def test_calculate_listing_price():
    result = calculate_listing_price(
        Decimal("1000000"),
        Decimal("50000")
    )

    assert result == Decimal("1150000.00")


# 2. Проверка допустимой цены

@pytest.mark.parametrize(
    "listing_price, market_price, expected",
    [
        ("1050000", "1000000", True),
        ("1100000", "1000000", True),
        ("1100000.01", "1000000", False)
    ]
)
def test_listing_price_allowed(
        listing_price,
        market_price,
        expected
):
    result = is_listing_price_allowed(
        Decimal(listing_price),
        Decimal(market_price)
    )

    assert result is expected


# 3. Проверка невозможности продажи в убыток

def test_sale_price_below_total_cost():
    result = is_sale_price_allowed(
        sale_price=Decimal("1000000"),
        listing_price=Decimal("1150000"),
        purchase_price=Decimal("1000000"),
        preparation_cost=Decimal("50000")
    )

    assert result is False


# 4. Проверка расчёта маржинальности при нулевой выручке

def test_profit_margin_zero_revenue():
    result = calculate_profit_margin(
        gross_profit=Decimal("0"),
        revenue=Decimal("0")
    )

    assert result == Decimal("0.00")


# 5. Проверка валидации диапазона цен

def test_invalid_price_range():
    with pytest.raises(ValidationError):
        CarFilters(
            min_price=Decimal("2000000"),
            max_price=Decimal("1000000")
        )


# 6. Проверка отрицательной цены продажи

def test_negative_sale_price():
    with pytest.raises(ValidationError):
        CarSale(sale_price=Decimal("-10000"))


# Fixtures для тестирования сервисного слоя

@pytest.fixture
def repository():
    return MagicMock(spec=CarRepository)


@pytest.fixture
def session():
    return MagicMock(spec=AsyncSession)


@pytest.fixture
def car_service(repository, session):
    return CarService(repository, session)


# 7. Проверка получения несуществующего автомобиля

@pytest.mark.asyncio
async def test_car_not_found(car_service, repository):
    repository.get_by_id = AsyncMock(return_value=None)

    with pytest.raises(CarNotFoundError):
        await car_service.get_by_id(999)

    repository.get_by_id.assert_awaited_once_with(
        999,
        for_update=False
    )


# 8. Проверка недопустимого перехода статуса

@pytest.mark.asyncio
async def test_cannot_prepare_sold_car(
        car_service,
        repository,
        session
):
    car = Car(
        id=1,
        status=CarStatus.SOLD
    )

    repository.get_by_id.return_value = car

    with pytest.raises(InvalidCarStatusTransitionError):
        await car_service.start_preparation(1)

    session.commit.assert_not_awaited()

    assert car.status == CarStatus.SOLD


# 9. Успешная публикация автомобиля

@pytest.mark.asyncio
async def test_publish_car(
        car_service,
        repository,
        session
):
    car = Car(
        id=1,
        status=CarStatus.PREPARING,
        purchase_price=Decimal("1000000"),
        preparation_cost=Decimal("50000"),
        market_price=Decimal("1100000")
    )

    repository.get_by_id.return_value = car

    result = await car_service.publish(1)

    assert result.status == CarStatus.ON_SALE
    assert result.listing_price == Decimal("1150000.00")

    repository.get_by_id.assert_awaited_once_with(
        1,
        for_update=True
    )

    session.commit.assert_awaited_once()


# 10. Проверка инструмента AI-агента

@pytest.mark.asyncio
async def test_search_cars_tool():
    service = MagicMock(spec=CarService)

    service.get_all.return_value = Page[CarResponse](
        total=0,
        limit=10,
        offset=0,
        items=[]
    )

    search_tool = create_search_cars_tool(service)

    result = await search_tool.ainvoke({
        "brand": "BMW",
        "car_status": "on_sale",
        "limit": 10
    })

    assert result == {
        "total": 0,
        "items": []
    }

    service.get_all.assert_awaited_once_with(
        CarFilters(
            brand="BMW",
            car_status=CarStatus.ON_SALE,
            limit=10
        )
    )