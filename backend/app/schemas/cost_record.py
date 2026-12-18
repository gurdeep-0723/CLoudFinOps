
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class CostRecordCreate(BaseModel):
    cloud_account_id: int = Field(gt=0)

    service_name: str = Field(
        min_length=1,
        max_length=150
    )

    region: str | None = Field(
        default=None,
        max_length=100
    )

    cost: Decimal = Field(
        ge=0,
        max_digits=15,
        decimal_places=4
    )

    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")] = "USD"

    usage_date: date


class CostRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cloud_account_id: int
    service_name: str
    region: str | None
    cost: Decimal
    currency: str
    usage_date: date
    created_at: datetime
