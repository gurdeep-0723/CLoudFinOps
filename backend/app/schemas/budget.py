
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class BudgetCreate(BaseModel):
    cloud_account_id: int = Field(gt=0)

    name: str = Field(
        min_length=1,
        max_length=150
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=15,
        decimal_places=4
    )

    currency: Annotated[
        str,
        Field(pattern=r"^[A-Z]{3}$")
    ] = "USD"

    start_date: date
    end_date: date


class BudgetUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150
    )

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=15,
        decimal_places=4
    )

    currency: Annotated[
        str | None,
        Field(pattern=r"^[A-Z]{3}$")
    ] = None

    start_date: date | None = None
    end_date: date | None = None


class BudgetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cloud_account_id: int
    name: str
    amount: Decimal
    currency: str
    start_date: date
    end_date: date
    created_at: datetime
