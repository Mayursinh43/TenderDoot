"""TenderDoot - AI-powered Government Tender Navigator for India."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    yield
    # Shutdown
    print("Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    description="""
    TenderDoot is an AI-powered tool that helps businesses discover government
    tender opportunities in India. It uses RAG (Retrieval-Augmented Generation)
    to match your business profile with relevant tenders based on NIC codes
    (National Industrial Classification).

    ## Features

    - **Smart Search**: Natural language search with AI-powered query interpretation
    - **Business Matching**: Profile-based tender recommendations using NIC codes
    - **AI Analysis**: Deep analysis of tender opportunities
    - **Personalization**: Save preferences and track opportunities

    ## Quick Start

    1. Register an account
    2. Create your business profile with NIC code
    3. Search for tenders using natural language
    4. Analyze opportunities with AI assistance
    """,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["health"])
async def root():
    """Root endpoint - health check."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "healthy",
        "message": "Welcome to TenderDoot API. Visit /api/docs for documentation.",
    }


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
