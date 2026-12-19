from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select
from decimal import Decimal

from dealership_api.models import Car
from dealership_api.enums import CarStatus


class AnalyticsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_financial_statistics(self) -> dict:
        profit_expr = Car.sale_price - Car.purchase_price - Car.preparation_cost

        stmt = select(
            func.count(Car.id).label("sold_count"),
            func.coalesce(func.sum(Car.sale_price), Decimal("0.00")).label("revenue"),
            func.coalesce(func.sum(Car.purchase_price), Decimal("0.00")).label("total_purchase_cost"),
            func.coalesce(func.sum(Car.preparation_cost), Decimal("0.00")).label("total_preparation_cost"),
            func.coalesce(func.sum(profit_expr), Decimal("0.00")).label("gross_profit"),
            func.coalesce(func.avg(profit_expr), Decimal("0.00")).label("average_profit")
        ).where(Car.status == CarStatus.SOLD)

        result = await self.session.execute(stmt)

        dict_result = dict(result.mappings().one())

        return dict_result

    async def get_brand_statistics(self, min_sold_count: int) -> list[dict]:
        profit_expr = Car.sale_price - Car.purchase_price - Car.preparation_cost
        gross_profit = func.coalesce(func.sum(profit_expr), Decimal("0.00"))

        stmt = (select(
            Car.brand,
            func.count(Car.id).label("sold_count"),
            func.coalesce(func.sum(Car.sale_price), Decimal("0.00")).label("revenue"),
            func.coalesce(func.sum(Car.purchase_price), Decimal("0.00")).label("total_purchase_cost"),
            func.coalesce(func.sum(Car.preparation_cost), Decimal("0.00")).label("total_preparation_cost"),
            gross_profit.label("gross_profit"),
            func.coalesce(func.avg(profit_expr), Decimal("0.00")).label("average_profit")
        ).where(Car.status == CarStatus.SOLD).group_by(Car.brand).having(func.count(Car.id) >= min_sold_count)
                .order_by(gross_profit.desc(), Car.brand.asc()))

        result = await self.session.execute(stmt)

        return [dict(row) for row in result.mappings().all()]


