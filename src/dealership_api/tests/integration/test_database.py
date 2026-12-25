from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from dealership_api.enums import (
    CarStatus,
    CarCondition,
    ExpenseCategory
)
from dealership_api.models import Car, KnowledgeChunk
from dealership_api.schemas import (
    CarCreate,
    CarFilters,
    CarSale,
    ExpenseCreate
)
from dealership_api.repositories.cars import CarRepository
from dealership_api.repositories.expenses import ExpenseRepository
from dealership_api.repositories.analytics import AnalyticsRepository
from dealership_api.repositories.knowledge import KnowledgeRepository
from dealership_api.services.cars import CarService
from dealership_api.services.expenses import ExpenseService


def make_car_data(
        number: int = 1,
        brand: str = "BMW"
) -> CarCreate:
    return CarCreate(
        vin=f"TEST{number:013d}",
        brand=brand,
        model="320i",
        year=2018,
        mileage=125000,
        owners_count=2,
        condition=CarCondition.GOOD,
        purchase_price=Decimal("1000000.00"),
        market_price=Decimal("1100000.00")
    )


# 1. Создание автомобиля и получение его из БД

@pytest.mark.asyncio
async def test_create_and_get_car(db_session):
    repository = CarRepository(db_session)
    service = CarService(repository, db_session)

    car = await service.create(make_car_data())
    car_id = car.id

    db_session.expunge_all()

    saved_car = await repository.get_by_id(car_id)

    assert saved_car is not None
    assert saved_car.brand == "BMW"
    assert saved_car.status == CarStatus.BOUGHT
    assert saved_car.purchase_price == Decimal("1000000.00")


# 2. Фильтрация и пагинация

@pytest.mark.asyncio
async def test_car_filtering_and_pagination(db_session):
    repository = CarRepository(db_session)
    service = CarService(repository, db_session)

    await service.create(make_car_data(1, "BMW"))
    await service.create(make_car_data(2, "BMW"))
    await service.create(make_car_data(3, "Audi"))

    filters = CarFilters(
        brand="bmw",
        limit=1,
        offset=0
    )

    page = await service.get_all(filters)

    assert page.total == 2
    assert len(page.items) == 1
    assert page.items[0].brand == "BMW"


# 3. Проверка уникальности активного VIN

@pytest.mark.asyncio
async def test_duplicate_active_vin(db_session):
    repository = CarRepository(db_session)

    repository.add(Car(**make_car_data().model_dump()))
    await db_session.flush()

    repository.add(Car(**make_car_data().model_dump()))

    with pytest.raises(IntegrityError):
        await db_session.flush()

    await db_session.rollback()


# 4. Повторный выкуп проданного автомобиля

@pytest.mark.asyncio
async def test_repurchase_sold_car(db_session):
    repository = CarRepository(db_session)

    sold_car = Car(
        **make_car_data().model_dump(),
        status=CarStatus.SOLD,
        sale_price=Decimal("1100000")
    )

    repository.add(sold_car)
    await db_session.flush()

    new_car = Car(**make_car_data().model_dump())

    repository.add(new_car)
    await db_session.flush()

    assert new_car.id != sold_car.id
    assert new_car.vin == sold_car.vin
    assert new_car.status == CarStatus.BOUGHT


# 5. Полный жизненный цикл автомобиля

@pytest.mark.asyncio
async def test_car_lifecycle(db_session):
    car_repository = CarRepository(db_session)
    expense_repository = ExpenseRepository(db_session)

    car_service = CarService(
        car_repository,
        db_session
    )

    expense_service = ExpenseService(
        car_repository,
        expense_repository,
        db_session
    )

    car = await car_service.create(make_car_data())

    await car_service.start_preparation(car.id)

    await expense_service.create(
        car.id,
        ExpenseCreate(
            category=ExpenseCategory.REPAIR,
            description="Замена деталей",
            amount=Decimal("50000")
        )
    )

    published_car = await car_service.publish(car.id)

    assert published_car.listing_price == Decimal("1150000")
    assert published_car.status == CarStatus.ON_SALE

    sold_car = await car_service.sell(
        car.id,
        CarSale(sale_price=Decimal("1100000"))
    )

    assert sold_car.status == CarStatus.SOLD
    assert sold_car.sale_price == Decimal("1100000")
    assert sold_car.sold_at is not None

    car_id = sold_car.id
    db_session.expunge_all()

    saved_car = await car_repository.get_with_expenses(car_id)

    assert saved_car.status == CarStatus.SOLD
    assert saved_car.preparation_cost == Decimal("50000")
    assert len(saved_car.expenses) == 1


# 6. Проверка финансовой аналитики

@pytest.mark.asyncio
async def test_financial_statistics(db_session):
    car_repository = CarRepository(db_session)
    analytics_repository = AnalyticsRepository(db_session)

    sold_car = Car(
        **make_car_data(1).model_dump(),
        status=CarStatus.SOLD,
        preparation_cost=Decimal("50000"),
        sale_price=Decimal("1150000")
    )

    bought_car = Car(**make_car_data(2).model_dump())

    car_repository.add(sold_car)
    car_repository.add(bought_car)

    await db_session.flush()

    statistics = await analytics_repository.get_financial_statistics()

    assert statistics["sold_count"] == 1
    assert statistics["revenue"] == Decimal("1150000")
    assert statistics["gross_profit"] == Decimal("100000")


# 7. Проверка векторного поиска через pgvector

@pytest.mark.asyncio
async def test_vector_search(db_session):
    repository = KnowledgeRepository(db_session)

    first_vector = [1.0, 0.0] + [0.0] * 2046
    second_vector = [0.0, 1.0] + [0.0] * 2046

    repository.add_all([
        KnowledgeChunk(
            source="test.md",
            chunk_index=0,
            content="Информация о продаже автомобилей",
            embedding_model="test-model",
            embedding=first_vector
        ),
        KnowledgeChunk(
            source="test.md",
            chunk_index=1,
            content="Информация о пользователях",
            embedding_model="test-model",
            embedding=second_vector
        )
    ])

    await db_session.flush()

    result = await repository.search(
        query_embedding=first_vector,
        embedding_model="test-model",
        limit=1
    )

    assert len(result) == 1
    assert result[0].chunk_index == 0