from pydantic import BaseModel, Field, ConfigDict
from langchain_core.tools import tool, BaseTool

from dealership_api.schemas import CarFilters
from dealership_api.services.cars import CarService
from dealership_api.enums import CarStatus


class SearchCarsArgs(BaseModel):

    brand: str | None = Field(
        default=None,
        min_length=1,
        max_length=50,
        description="Марка автомобиля, например BMW"
    )

    model: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Модель автомобиля, например X5"
    )

    car_status: CarStatus | None = Field(
        default=None,
        description="Текущий статус автомобиля"
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=20,
        description="Максимальное количество автомобилей"
    )

    model_config = ConfigDict(extra="forbid")


def create_search_cars_tool(
        car_service: CarService
) -> BaseTool:
    @tool(args_schema=SearchCarsArgs)
    async def search_cars(
            brand: str | None = None,
            model: str | None = None,
            car_status: CarStatus | None = None,
            limit: int = 10
    ) -> dict:
        """Поиск актуальных автомобилей в каталоге автосалона.

        Используй этот инструмент для получения информации
        о наличии автомобилей, их моделях, статусах и ценах.
        """

        filters = CarFilters(
            brand=brand,
            model=model,
            car_status=car_status,
            limit=limit
        )

        page = await car_service.get_all(filters)

        return {
            "total": page.total,
            "items": [
                car.model_dump(
                    mode="json",
                    include={
                        "id",
                        "brand",
                        "model",
                        "year",
                        "mileage",
                        "condition",
                        "status",
                        "listing_price"
                    }
                )
                for car in page.items
            ]
        }

    return search_cars