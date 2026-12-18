
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, HTTPException
from sqlalchemy import func

from app.database.session import SessionLocal
from app.models.cost_record import CostRecord


router = APIRouter(
    prefix="/api/optimization",
    tags=["Cost Optimization"]
)


def get_service_costs(
    db,
    cloud_account_id=None,
    start_date=None,
    end_date=None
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

    return (
        query
        .group_by(
            CostRecord.service_name,
            CostRecord.currency
        )
        .order_by(func.sum(CostRecord.cost).desc())
        .all()
    )


def validate_dates(start_date, end_date):
    if start_date and end_date and end_date < start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date."
        )


@router.get("/expensive-services")
def get_expensive_services(
    cloud_account_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None
):
    validate_dates(start_date, end_date)

    db = SessionLocal()

    try:
        results = get_service_costs(
            db,
            cloud_account_id,
            start_date,
            end_date
        )

        return {
            "expensive_services": [
                {
                    "service_name": row.service_name,
                    "currency": row.currency,
                    "total_cost": float(row.total_cost)
                }
                for row in results
            ]
        }

    finally:
        db.close()


@router.get("/recommendations")
def get_optimization_recommendations(
    cloud_account_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None
):
    validate_dates(start_date, end_date)

    db = SessionLocal()

    try:
        results = get_service_costs(
            db,
            cloud_account_id,
            start_date,
            end_date
        )

        recommendations = []

        for row in results[:5]:
            total_cost = Decimal(str(row.total_cost))
            estimated_savings = (
                total_cost * Decimal("0.10")
            ).quantize(Decimal("0.01"))

            recommendations.append({
                "service_name": row.service_name,
                "currency": row.currency,
                "current_cost": float(total_cost),
                "estimated_savings": float(estimated_savings),
                "recommendation": (
                    f"Review {row.service_name} usage, "
                    "resource utilization, and pricing options "
                    "to identify possible cost savings."
                ),
                "priority": (
                    "high" if total_cost >= Decimal("100")
                    else "medium"
                ),
                "note": (
                    "Savings are an illustrative 10% estimate, "
                    "not verified or guaranteed savings."
                )
            })

        return {
            "total_recommendations": len(recommendations),
            "recommendations": recommendations
        }

    finally:
        db.close()


@router.get("/summary")
def get_optimization_summary(
    cloud_account_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None
):
    validate_dates(start_date, end_date)

    db = SessionLocal()

    try:
        results = get_service_costs(
            db,
            cloud_account_id,
            start_date,
            end_date
        )

        totals_by_currency = {}

        for row in results:
            currency = row.currency

            totals_by_currency[currency] = (
                totals_by_currency.get(
                    currency,
                    Decimal("0")
                )
                + Decimal(str(row.total_cost))
            )

        return {
            "total_services": len(results),
            "spending_by_currency": [
                {
                    "currency": currency,
                    "total_cost": float(total)
                }
                for currency, total in totals_by_currency.items()
            ],
            "highest_cost_service": (
                {
                    "service_name": results[0].service_name,
                    "currency": results[0].currency,
                    "total_cost": float(results[0].total_cost)
                }
                if results else None
            )
        }

    finally:
        db.close()
