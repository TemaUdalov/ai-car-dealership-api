from fastapi import APIRouter, Query, status, Depends
from typing import Annotated

from dealership_api.dependencies import CarServiceDep, get_current_user, require_roles
from dealership_api.schemas import CarResponse, CarDetailResponse, CarCreate, CarFilters, CarReplace, CarUpdate, \
    CarSale, Page
from dealership_api.models import Car
from dealership_api.enums import UserRole

router = APIRouter(
    prefix="/cars",
    tags=["Cars"],
    dependencies=[Depends(get_current_user)]
)

@router.get("", response_model=Page[CarResponse])
async def get_cars(
        service: CarServiceDep,
        filters: Annotated[CarFilters, Query()]
) -> Page[CarResponse]:
    return await service.get_all(filters)



@router.get("/{car_id}", response_model=CarResponse)
async def get_car(service: CarServiceDep, car_id: int) -> Car:
    return await service.get_by_id(car_id)


@router.post(
    "",
    response_model=CarResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.SELECTOR))]
)
async def create_car(service: CarServiceDep, car: CarCreate) -> Car:
    return await service.create(car)


@router.patch(
    "/{car_id}", response_model=CarResponse
)
async def update_car(service: CarServiceDep, car_id: int, car: CarUpdate) -> Car:
    return await service.update(car_id, car)



@router.put("/{car_id}", response_model=CarResponse)
async def replace_car(service: CarServiceDep, car_id: int, car: CarReplace) -> Car:
    return await service.replace(car_id, car)


@router.delete("/{car_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_roles(UserRole.ADMIN))])
async def delete_car(service: CarServiceDep, car_id: int) -> None:
    return await service.delete(car_id)


@router.post("/{car_id}/start-preparation", response_model=CarResponse,
             dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))])
async def start_car_preparation(service: CarServiceDep, car_id: int) -> Car:
    return await service.start_preparation(car_id)


@router.get("/{car_id}/details", response_model=CarDetailResponse)
async def get_car_details(service: CarServiceDep, car_id: int) -> Car:
    return await service.get_with_expenses(car_id)


@router.post(
    "/{car_id}/publish",
    response_model=CarResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))]
)
async def publish_car(service: CarServiceDep, car_id: int) -> Car:
    return await service.publish(car_id)


@router.post(
    "/{car_id}/sell",
    response_model=CarResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))]
)
async def sell_car(service: CarServiceDep, car_id: int, sale: CarSale) -> Car:
    return await service.sell(car_id, sale)