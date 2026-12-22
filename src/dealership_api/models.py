from datetime import datetime
from decimal import Decimal

from pgvector.sqlalchemy import VECTOR
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Enum, Numeric, DateTime, func, CheckConstraint, Index, text, ForeignKey, \
    ForeignKeyConstraint, Boolean, true, Text, UniqueConstraint

from dealership_api.enums import CarStatus, CarCondition, ExpenseCategory, UserRole


class Base(DeclarativeBase):
    pass

class Car(Base):
    __tablename__ = "cars"

    __table_args__ = (
        CheckConstraint(
            "length(vin) = 17",
            name="ck_cars_vin_length"
        ),
        CheckConstraint(
            "year >= 1900",
            name="ck_cars_year"
        ),
        CheckConstraint(
            "mileage >= 0",
            name="ck_cars_mileage"
        ),
        CheckConstraint(
            "owners_count >= 0",
            name="ck_cars_owners_count"
        ),
        CheckConstraint(
            "purchase_price > 0",
            name="ck_cars_purchase_price"
        ),
        CheckConstraint(
            "market_price > 0",
            name="ck_cars_market_price"
        ),
        CheckConstraint(
            "preparation_cost >= 0",
            name="ck_cars_preparation_cost"
        ),
        CheckConstraint(
            "listing_price > 0",
            name="ck_cars_listing_price"
        ),
        CheckConstraint(
            "sale_price > 0",
            name="ck_cars_sale_price"
        ),
        Index(
            "uq_cars_active_vin",
            "vin",
            unique=True,
            postgresql_where=text("status != 'sold'")
        )
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    vin: Mapped[str] = mapped_column(String(17), nullable=False)
    brand: Mapped[str] = mapped_column(String(50), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    year: Mapped[int] = mapped_column(nullable=False)
    mileage: Mapped[int] = mapped_column(nullable=False)
    owners_count: Mapped[int] = mapped_column(nullable=False)

    condition: Mapped[CarCondition] = mapped_column(
        Enum(
            CarCondition,
            name="car_condition",
            values_callable=lambda enum: [item.value for item in enum]
        ),
        nullable=False
    )

    status: Mapped[CarStatus] = mapped_column(
        Enum(
            CarStatus,
            name="car_status",
            values_callable=lambda enum: [item.value for item in enum]
        ),
        nullable=False, server_default=CarStatus.BOUGHT.value
    )

    purchase_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    market_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    preparation_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2),
                                                      nullable=False, server_default="0")
    listing_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    sale_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)


    purchased_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False,
                                                   server_default=func.now())
    sold_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    expenses: Mapped[list["PreparationExpense"]] = relationship(
        back_populates="car",
        passive_deletes="all",
        lazy="raise"
    )


class PreparationExpense(Base):
    __tablename__ = "preparation_expenses"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_preparation_expenses_amount"
        ),
        ForeignKeyConstraint (
            columns=["car_id"],
            refcolumns=["cars.id"],
            ondelete="RESTRICT",
            name="fk_preparation_expenses_car_id"
        ),
        Index(
            "ix_preparation_expenses_car_id",
            "car_id",
            unique=False
        )
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    car_id: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[ExpenseCategory] = mapped_column(
        Enum(
            ExpenseCategory,
            name="expense_category",
            values_callable=lambda enum: [item.value for item in enum]
        ), nullable=False
    )
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    car: Mapped["Car"] = relationship(
        back_populates="expenses",
        lazy="raise"
    )


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "length(username) >= 3",
            name="ck_users_username_length"
        ),
        CheckConstraint(
            "length(trim(full_name)) > 0",
            name="ck_users_full_name_length"
        ),
        CheckConstraint(
            "length(password_hash) > 0",
            name="ck_users_password_hash_length"
        ),
        CheckConstraint(
            "created_at <= updated_at",
            name="ck_users_dates"
        )
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(
        UserRole,
        name="user_role",
        values_callable=lambda enum: [item.value for item in enum]
    ), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=true(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    __table_args__ = (
        UniqueConstraint(
            "source",
            "chunk_index",
            name="uq_knowledge_chunks_source_index"
        ),
        CheckConstraint(
            "chunk_index >= 0",
            name="ck_knowledge_chunks_index"
        )
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding_model: Mapped[str] = mapped_column(String(255), nullable=False)
    embedding: Mapped[str] = mapped_column(VECTOR(2048), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)