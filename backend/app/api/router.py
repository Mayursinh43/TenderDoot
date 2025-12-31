"""Main API router configuration."""

from fastapi import APIRouter

from app.api.endpoints import auth, tenders, users, nic_codes

api_router = APIRouter()

# Auth routes
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["authentication"],
)

# Tender routes
api_router.include_router(
    tenders.router,
    prefix="/tenders",
    tags=["tenders"],
)

# User routes
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["users"],
)

# NIC code routes
api_router.include_router(
    nic_codes.router,
    prefix="/nic-codes",
    tags=["nic-codes"],
)
