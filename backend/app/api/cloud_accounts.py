
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.organization import Organization
from app.models.cloud_account import CloudAccount
from app.schemas.cloud_account import (
    CloudAccountCreate,
    CloudAccountResponse
)

router = APIRouter(
    prefix="/api/cloud-accounts",
    tags=["Cloud Accounts"]
)


# CREATE CLOUD ACCOUNT
@router.post(
    "",
    response_model=CloudAccountResponse,
    status_code=status.HTTP_201_CREATED
)
def create_cloud_account(
    account_data: CloudAccountCreate,
    db: Session = Depends(get_db)
):
    organization = db.get(
        Organization,
        account_data.organization_id
    )

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    account = CloudAccount(**account_data.model_dump())

    db.add(account)

    try:
        db.commit()
        db.refresh(account)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This cloud account is already registered"
        )

    return account


# GET CLOUD ACCOUNTS
@router.get(
    "",
    response_model=list[CloudAccountResponse]
)
def get_cloud_accounts(
    organization_id: int | None = None,
    db: Session = Depends(get_db)
):
    statement = select(CloudAccount)

    if organization_id is not None:
        statement = statement.where(
            CloudAccount.organization_id == organization_id
        )

    statement = statement.order_by(CloudAccount.id)

    return db.scalars(statement).all()


# UPDATE CLOUD ACCOUNT
@router.put(
    "/{account_id}",
    response_model=CloudAccountResponse
)
def update_cloud_account(
    account_id: int,
    account_data: CloudAccountCreate,
    db: Session = Depends(get_db)
):
    account = db.get(CloudAccount, account_id)

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Cloud account not found"
        )

    organization = db.get(
        Organization,
        account_data.organization_id
    )

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    for key, value in account_data.model_dump().items():
        setattr(account, key, value)

    try:
        db.commit()
        db.refresh(account)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This cloud account is already registered"
        )

    return account


# ACTIVATE / DEACTIVATE CLOUD ACCOUNT
@router.patch(
    "/{account_id}/status",
    response_model=CloudAccountResponse
)
def update_cloud_account_status(
    account_id: int,
    is_active: bool,
    db: Session = Depends(get_db)
):
    account = db.get(CloudAccount, account_id)

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Cloud account not found"
        )

    account.is_active = is_active

    db.commit()
    db.refresh(account)

    return account


# DELETE CLOUD ACCOUNT
@router.delete(
    "/{account_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_cloud_account(
    account_id: int,
    db: Session = Depends(get_db)
):
    account = db.get(CloudAccount, account_id)

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Cloud account not found"
        )

    db.delete(account)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
