
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.organization import Organization
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationResponse
)

router = APIRouter(
    prefix="/api/organizations",
    tags=["Organizations"]
)


@router.post(
    "",
    response_model=OrganizationResponse,
    status_code=201
)
def create_organization(
    organization_data: OrganizationCreate,
    db: Session = Depends(get_db)
):
    organization = Organization(
        name=organization_data.name
    )

    db.add(organization)
    db.commit()
    db.refresh(organization)

    return organization


@router.get("", response_model=list[OrganizationResponse])
def get_organizations(db: Session = Depends(get_db)):
    statement = select(Organization).order_by(Organization.id)

    return db.scalars(statement).all()


@router.get("/{organization_id}", response_model=OrganizationResponse)
def get_organization(
    organization_id: int,
    db: Session = Depends(get_db)
):
    organization = db.get(Organization, organization_id)

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    return organization
