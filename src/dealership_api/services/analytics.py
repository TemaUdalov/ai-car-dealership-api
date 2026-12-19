from decimal import Decimal, ROUND_HALF_UP

from dealership_api.repositories.analytics import AnalyticsRepository
from dealership_api.schemas import FinancialStatisticsResponse, BrandStatisticsResponse
from dealership_api.pricing import calculate_profit_margin

class AnalyticsService:
    def __init__(self, repository: AnalyticsRepository) -> None:
        self.repository = repository

    async def get_financial_statistics(self) -> FinancialStatisticsResponse:
        dict_result = await self.repository.get_financial_statistics()

        self._calculate_statistics(dict_result)

        return FinancialStatisticsResponse(**dict_result)


    async def get_brand_statistics(self, min_sold_count: int) -> list[BrandStatisticsResponse]:
        dict_result = await self.repository.get_brand_statistics(min_sold_count)

        for curr_dict in dict_result:
            self._calculate_statistics(curr_dict)

        return [BrandStatisticsResponse(**brand) for brand in dict_result]

    @staticmethod
    def _calculate_statistics(self, statistics: dict) -> None:
        statistics["total_cost"] = statistics["total_purchase_cost"] + statistics["total_preparation_cost"]

        statistics["average_profit"] = statistics["average_profit"].quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        statistics["profit_margin"] = calculate_profit_margin(
            statistics["gross_profit"], statistics["revenue"]
        )
