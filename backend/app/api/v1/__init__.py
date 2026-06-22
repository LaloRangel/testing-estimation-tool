"""
API Version 1
Main API router that includes all endpoint routers
"""
from fastapi import APIRouter
from .auth import router as auth_router
from .parameters import router as parameters_router
from .activities import router as activities_router
from .estimations import router as estimations_router

# Create main API router
api_router = APIRouter()

# Include all sub-routers
api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(parameters_router, prefix="/parameters", tags=["Parameters"])
api_router.include_router(activities_router, prefix="/activities", tags=["Activities"])
api_router.include_router(estimations_router, prefix="/estimations", tags=["Estimations"])

# Made with Bob
