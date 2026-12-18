
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class CloudAccount(Base):
    __tablename__ = "cloud_accounts"

    __table_args__ = (
        CheckConstraint(
            "provider IN ('aws', 'azure', 'gcp')",
            name="check_cloud_provider"
        ),
        UniqueConstraint(
            "organization_id",
            "provider",
            "account_identifier",
            name="uq_org_provider_account"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    provider: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    account_identifier: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    display_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    organization = relationship(
        "Organization",
        back_populates="cloud_accounts"
    )
