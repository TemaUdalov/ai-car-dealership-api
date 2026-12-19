from fastapi import APIRouter, Query, Depends
from typing import Annotated

from dealership_api.enums import UserRole
from dealership_api.schemas import FinancialStatisticsResponse, BrandStatisticsResponse
from dealership_api.dependencies import AnalyticsServiceDep, require_roles

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))]
)

@router.get(
    "/finance",
    response_model=FinancialStatisticsResponse
)
async def get_financial_statistics(service: AnalyticsServiceDep) -> FinancialStatisticsResponse:

    return await service.get_financial_statistics()



@router.get(
    "/brands",
    response_model=list[BrandStatisticsResponse]
)
async def get_brand_statistics(service: AnalyticsServiceDep, min_sold_count: Annotated[int, Query(ge=1)] = 1)\
        -> list[BrandStatisticsResponse]:

    return await service.get_brand_statistics(min_sold_count)

