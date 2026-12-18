
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.budget import Budget
from app.models.cloud_account import CloudAccount
from app.models.cost_record import CostRecord
from app.schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
)

router = APIRouter(
    prefix="/api/budgets",
    tags=["Budgets"]
)


def calculate_budget_usage(db: Session, budget: Budget):
    spent = (
        db.query(func.coalesce(func.sum(CostRecord.cost), 0))
        .filter(
            CostRecord.cloud_account_id == budget.cloud_account_id,
            CostRecord.usage_date >= budget.start_date,
            CostRecord.usage_date <= budget.end_date,
            CostRecord.currency == budget.currency,
        )
        .scalar()
    )

    spent = Decimal(str(spent))
    remaining = budget.amount - spent
    percentage_used = (spent / budget.amount) * 100

    if percentage_used >= 100:
        status_text = "exceeded"
    elif percentage_used >= 80:
        status_text = "warning"
    else:
        status_text = "healthy"

    return {
        "budget_id": budget.id,
        "budget_name": budget.name,
        "budget_amount": budget.amount,
        "currency": budget.currency,
        "total_spent": spent,
        "remaining": remaining,
        "percentage_used": round(percentage_used, 2),
        "status": status_text,
        "start_date": budget.start_date,
        "end_date": budget.end_date,
    }


@router.post(
    "",
    response_model=BudgetResponse,
    status_code=status.HTTP_201_CREATED
)
def create_budget(
    budget_data: BudgetCreate,
    db: Session = Depends(get_db)
):
    if budget_data.end_date < budget_data.start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date."
        )

    cloud_account = db.query(CloudAccount).filter(
        CloudAccount.id == budget_data.cloud_account_id
    ).first()

    if not cloud_account:
        raise HTTPException(
            status_code=404,
            detail="Cloud account not found."
        )

    new_budget = Budget(**budget_data.model_dump())

    db.add(new_budget)
    db.commit()
    db.refresh(new_budget)

    return new_budget


@router.get("", response_model=list[BudgetResponse])
def get_budgets(
    cloud_account_id: int | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Budget)

    if cloud_account_id is not None:
        query = query.filter(
            Budget.cloud_account_id == cloud_account_id
        )

    return query.order_by(Budget.id.desc()).all()


@router.get("/{budget_id}", response_model=BudgetResponse)
def get_budget(
    budget_id: int,
    db: Session = Depends(get_db)
):
    budget = db.query(Budget).filter(
        Budget.id == budget_id
    ).first()

    if not budget:
        raise HTTPException(
            status_code=404,
            detail="Budget not found."
        )

    return budget


@router.get("/{budget_id}/usage")
def get_budget_usage(
    budget_id: int,
    db: Session = Depends(get_db)
):
    budget = db.query(Budget).filter(
        Budget.id == budget_id
    ).first()

    if not budget:
        raise HTTPException(
            status_code=404,
            detail="Budget not found."
        )

    return calculate_budget_usage(db, budget)


@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    budget_data: BudgetUpdate,
    db: Session = Depends(get_db)
):
    budget = db.query(Budget).filter(
        Budget.id == budget_id
    ).first()

    if not budget:
        raise HTTPException(
            status_code=404,
            detail="Budget not found."
        )

    update_data = budget_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update fields were provided."
        )

    new_start_date = update_data.get(
        "start_date", budget.start_date
    )
    new_end_date = update_data.get(
        "end_date", budget.end_date
    )

    if new_start_date is None or new_end_date is None:
        raise HTTPException(
            status_code=400,
            detail="Budget dates cannot be null."
        )

    if new_end_date < new_start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date."
        )

    for field, value in update_data.items():
        setattr(budget, field, value)

    db.commit()
    db.refresh(budget)

    return budget


@router.delete(
    "/{budget_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db)
):
    budget = db.query(Budget).filter(
        Budget.id == budget_id
    ).first()

    if not budget:
        raise HTTPException(
            status_code=404,
            detail="Budget not found."
        )

    db.delete(budget)
    db.commit()

    return None
