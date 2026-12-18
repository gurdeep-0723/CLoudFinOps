
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field


class CostRecordUpdate(BaseModel):
    service_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150
    )

    region: str | None = Field(
        default=None,
        max_length=100
    )

    cost: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=15,
        decimal_places=4
    )

    currency: Annotated[
        str | None,
        Field(pattern=r"^[A-Z]{3}$")
    ] = None

    usage_date: date | None = None
