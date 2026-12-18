
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.cloud_account import CloudAccount
from app.models.cost_record import CostRecord
from app.schemas.cost_record import CostRecordCreate, CostRecordResponse
from app.schemas.cost_record_update import CostRecordUpdate

router = APIRouter(
    prefix="/api/costs",
    tags=["Costs"]
)


# 1. CREATE COST RECORD
@router.post(
    "",
    response_model=CostRecordResponse,
    status_code=status.HTTP_201_CREATED
)
def create_cost_record(
    cost_data: CostRecordCreate,
    db: Session = Depends(get_db)
):
    cloud_account = db.query(CloudAccount).filter(
        CloudAccount.id == cost_data.cloud_account_id
    ).first()

    if cloud_account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cloud account not found"
        )

    cost_record = CostRecord(**cost_data.model_dump())

    db.add(cost_record)
    db.commit()
    db.refresh(cost_record)

    return cost_record


# 2. GET COST RECORDS WITH FILTERS
@router.get(
    "",
    response_model=list[CostRecordResponse]
)
def get_cost_records(
    cloud_account_id: int | None = None,
    service_name: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(CostRecord)

    if cloud_account_id is not None:
        query = query.filter(
            CostRecord.cloud_account_id == cloud_account_id
        )

    if service_name is not None:
        query = query.filter(
            CostRecord.service_name.ilike(f"%{service_name}%")
        )

    if start_date is not None:
        query = query.filter(
            CostRecord.usage_date >= start_date
        )

    if end_date is not None:
        query = query.filter(
            CostRecord.usage_date <= end_date
        )

    cost_records = query.order_by(
        CostRecord.usage_date.desc()
    ).all()

    return cost_records


# 3. GET TOTAL COST SUMMARY
@router.get("/summary")
def get_cost_summary(
    cloud_account_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(
        func.coalesce(func.sum(CostRecord.cost), 0)
    )

    if cloud_account_id is not None:
        query = query.filter(
            CostRecord.cloud_account_id == cloud_account_id
        )

    if start_date is not None:
        query = query.filter(
            CostRecord.usage_date >= start_date
        )

    if end_date is not None:
        query = query.filter(
            CostRecord.usage_date <= end_date
        )

    total_cost = query.scalar()

    return {
        "cloud_account_id": cloud_account_id,
        "start_date": start_date,
        "end_date": end_date,
        "total_cost": total_cost
    }

# 4. GET COST BREAKDOWN BY SERVICE
@router.get("/breakdown/service")
def get_cost_breakdown_by_service(
    cloud_account_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(
        CostRecord.service_name,
        CostRecord.currency,
        func.sum(CostRecord.cost).label("total_cost")
    )

    if cloud_account_id is not None:
        query = query.filter(
            CostRecord.cloud_account_id == cloud_account_id
        )

    if start_date is not None:
        query = query.filter(
            CostRecord.usage_date >= start_date
        )

    if end_date is not None:
        query = query.filter(
            CostRecord.usage_date <= end_date
        )

    results = query.group_by(
        CostRecord.service_name,
        CostRecord.currency
    ).order_by(
        func.sum(CostRecord.cost).desc()
    ).all()


    return [
        {
            "service_name": row.service_name,
            "currency": row.currency,
            "total_cost": row.total_cost
        }
        for row in results
    ]


# 5. UPDATE COST RECORD
@router.put(
    "/{cost_id}",
    response_model=CostRecordResponse
)
def update_cost_record(
    cost_id: int,
    cost_data: CostRecordUpdate,
    db: Session = Depends(get_db)
):
    cost_record = db.query(CostRecord).filter(
        CostRecord.id == cost_id
    ).first()

    if cost_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cost record not found"
        )

    update_data = cost_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(cost_record, field, value)

    db.commit()
    db.refresh(cost_record)

    return cost_record

# 6. DELETE COST RECORD
@router.delete(
    "/{cost_id}",
    status_code=status.HTTP_200_OK
)
def delete_cost_record(
    cost_id: int,
    db: Session = Depends(get_db)
):
    # Find the cost record
    cost_record = db.query(CostRecord).filter(
        CostRecord.id == cost_id
    ).first()

    # Check whether the record exists
    if cost_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cost record not found"
        )

    # Delete the record
    db.delete(cost_record)

    # Save the deletion
    db.commit()

    return {
        "message": "Cost record deleted successfully",
        "cost_id": cost_id
    }
