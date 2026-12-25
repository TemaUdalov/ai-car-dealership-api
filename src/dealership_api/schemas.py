from decimal import Decimal
from datetime import datetime
from typing import Literal, Self, TypeVar, Generic, Annotated
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict, model_validator, SecretStr, StringConstraints

from dealership_api.enums import CarCondition, CarStatus, ExpenseCategory, UserRole


class CarCreate(BaseModel):
    vin: str = Field(min_length=17, max_length=17)
    brand: str = Field(min_length=1, max_length=50)
    model: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=1900, le=datetime.now().year)
    mileage: int = Field(ge=0, le=2_147_483_647)
    owners_count: int = Field(ge=0, le=2_147_483_647)
    condition: CarCondition
    purchase_price: Decimal = Field(gt=0, max_digits= 12, decimal_places=2)
    market_price: Decimal = Field(gt=0, max_digits = 12, decimal_places=2)
    model_config = ConfigDict(extra="forbid")



class CarResponse(CarCreate):
    id: int
    status: CarStatus
    preparation_cost: Decimal
    listing_price: Decimal | None
    sale_price: Decimal | None
    purchased_at: datetime
    sold_at: datetime | None
    model_config = ConfigDict(from_attributes=True)



class CarUpdate(BaseModel):
    brand: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )
    model: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )
    year: int | None = Field(
        default=None,
        ge=1900,
        le=datetime.now().year
    )
    mileage: int | None = Field(
        default=None,
        ge=0,
        le=2_147_483_647
    )
    owners_count: int | None = Field(
        default=None,
        ge=0,
        le=2_147_483_647
    )
    condition: CarCondition | None = Field(
        default=None
    )
    market_price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    model_config = ConfigDict(extra='forbid')



class CarReplace(BaseModel):
    brand: str = Field(min_length=1, max_length=50)
    model: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=1900, le=datetime.now().year)
    mileage: int = Field(ge=0, le=2_147_483_647)
    owners_count: int = Field(ge=0, le=2_147_483_647)
    condition: CarCondition
    market_price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

    model_config = ConfigDict(extra="forbid")



class ExpenseCreate(BaseModel):
    category: ExpenseCategory
    description: str = Field(min_length=1, max_length=500)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

    model_config = ConfigDict(extra="forbid")


class ExpenseResponse(ExpenseCreate):
    id: int
    car_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CarDetailResponse(CarResponse):
    expenses: list[ExpenseResponse]


class CarSale(BaseModel):
    sale_price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

    model_config = ConfigDict(extra="forbid")


class FinancialStatisticsResponse(BaseModel):
    sold_count: int
    revenue: Decimal
    total_purchase_cost: Decimal
    total_preparation_cost: Decimal
    total_cost: Decimal
    gross_profit: Decimal
    average_profit: Decimal
    profit_margin: Decimal


class BrandStatisticsResponse(FinancialStatisticsResponse):
    brand: str

CarSortField = Literal[
    "id",
    "year",
    "mileage",
    "listing_price",
    "purchased_at"
]

class CarFilters(BaseModel):
    brand: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )
    model: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )
    car_status: CarStatus | None = None
    condition: CarCondition | None = None
    year: int | None = Field(
        default=None,
        ge=1900,
        le=datetime.now().year
    )
    search: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )
    min_price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2
    )
    max_price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2
    )
    min_year: int | None = Field(
        default=None,
        ge=1900,
        le=datetime.now().year
    )
    max_year: int | None = Field(
        default=None,
        ge=1900,
        le=datetime.now().year
    )
    min_mileage: int | None = Field(
        default=None,
        ge=0
    )
    max_mileage: int | None = Field(
        default=None,
        ge=0
    )
    sort_by: CarSortField = "id"
    sort_order: Literal["asc", "desc"] = "asc"
    limit: int = Field(
        default=20,
        ge=1,
        le=100
    )
    offset: int = Field(
        default=0,
        ge=0
    )

    @model_validator(mode="after")
    def validate_ranges(self) -> Self:
        if self.min_price is not None and self.max_price is not None:
            if self.min_price > self.max_price:
                raise ValueError("min price cannot exceed max price")

        if self.min_year is not None and self.max_year is not None:
            if self.min_year > self.max_year:
                raise ValueError("min year cannot exceed max year")

        if self.min_mileage is not None and self.max_mileage is not None:
            if self.min_mileage > self.max_mileage:
                raise ValueError("min mileage cannot exceed max mileage")

        return self

    model_config = ConfigDict(extra="forbid")

T = TypeVar("T")

class Page(BaseModel, Generic[T]):
    total: int = Field(ge=0)
    limit: int = Field(ge=1)
    offset: int = Field(ge=0)
    items: list[T]


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-z0-9_]+$")
    full_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    password: SecretStr = Field(min_length=15, max_length=128)
    role: UserRole

    model_config = ConfigDict(extra="forbid")


class UserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: SecretStr = Field(min_length=1, max_length=128)

    model_config = ConfigDict(extra="forbid")


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class UserRoleUpdate(BaseModel):
    role: UserRole

    model_config = ConfigDict(extra="forbid")


class UserActiveUpdate(BaseModel):
    is_active: bool

    model_config = ConfigDict(extra="forbid")


class AIQuestion(BaseModel):
    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=2000
        )
    ]

    model_config = ConfigDict(extra="forbid")


class AISource(BaseModel):
    source: str
    chunk_index: int


class AIResponse(BaseModel):
    answer: str
    retrieved_sources: list[AISource]


class AgentResponse(BaseModel):
    conversation_id: UUID
    answer: str
    used_tools: list[str]


class AgentQuestion(AIQuestion):
    conversation_id: UUID | None = None


