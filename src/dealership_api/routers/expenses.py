from fastapi import APIRouter, status, Depends
from typing import Sequence

from dealership_api.enums import UserRole
from dealership_api.schemas import ExpenseResponse, ExpenseCreate
from dealership_api.models import PreparationExpense
from dealership_api.dependencies import ExpenseServiceDep, get_current_user, require_roles

router = APIRouter(
    prefix="/cars/{car_id}/expenses",
    tags=["Expenses"],
    dependencies=[Depends(get_current_user)]
)


@router.post(
    "",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))]
)
async def add_expense(service: ExpenseServiceDep, car_id: int, expense: ExpenseCreate) -> PreparationExpense:
    return await service.create(car_id, expense)


@router.get(
    "",
    response_model=list[ExpenseResponse]
)
async def get_car_expenses(service: ExpenseServiceDep, car_id: int) -> Sequence[PreparationExpense]:
    return await service.get_all(car_id)
