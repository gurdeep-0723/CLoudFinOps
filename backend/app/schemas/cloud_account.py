
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CloudAccountCreate(BaseModel):
    organization_id: int
    provider: Literal["aws", "azure", "gcp"]
    account_identifier: str = Field(min_length=1, max_length=150)
    display_name: str | None = Field(default=None, max_length=150)


class CloudAccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    provider: str
    account_identifier: str
    display_name: str | None
    is_active: bool
    created_at: datetime
