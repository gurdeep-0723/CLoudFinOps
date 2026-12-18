
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.organizations import router as organizations_router
from app.api.cloud_accounts import router as cloud_accounts_router
from app.api.costs import router as costs_router
from app.api.budgets import router as budgets_router
from app.database.connection import get_db_connection
from app.api.optimization import router as optimization_router
app = FastAPI(
    title="CloudFinOps API",
    description="Multi-Cloud FinOps Management Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(organizations_router)
app.include_router(cloud_accounts_router)
app.include_router(costs_router)
app.include_router(budgets_router)
app.include_router(optimization_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to CloudFinOps",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "CloudFinOps"
    }


@app.get("/api/health/db")
def database_health_check():
    try:
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()

        return {
            "database": "connected",
            "result": result[0]
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

