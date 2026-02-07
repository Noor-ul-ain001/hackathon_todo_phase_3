"""
Todo Intelligence Platform - Backend Application
Main entry point for the FastAPI application
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import API routes
from src.api.chat import router as chat_router
from src.api.tasks import router as tasks_router
from src.api.tags import router as tags_router
from src.api.auth import router as auth_router
from src.api.projects import router as projects_router
from src.api.analytics import router as analytics_router
from src.api.user import router as user_router
from src.db.connection import get_db, create_db_and_tables
from src.models import *  # Import all models for database creation
from src.services.kafka_service import kafka_service
from src.config import settings
import logging

# Configure logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# Create FastAPI app with lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database
    await create_db_and_tables()

    # Initialize Kafka service with graceful degradation
    if settings.kafka_enabled:
        try:
            # Configure Kafka service with settings
            kafka_service.bootstrap_servers = settings.kafka_bootstrap_servers
            await kafka_service.start_producer()
            logger.info("✅ Kafka producer started successfully")
        except Exception as e:
            logger.warning(f"⚠️  Failed to start Kafka producer: {e}")
            logger.warning("Continuing without Kafka - events will not be published")
            settings.kafka_enabled = False
    else:
        logger.info("Kafka disabled in configuration")

    try:
        yield
    finally:
        # Cleanup
        if settings.kafka_enabled:
            try:
                await kafka_service.stop_producer()
                logger.info("Kafka producer stopped")
            except Exception as e:
                logger.error(f"Error stopping Kafka producer: {e}")


app = FastAPI(
    title="Todo Intelligence Platform API",
    description="AI-powered task management system with natural language processing",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development (restrict in production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(auth_router, prefix="/api", tags=["auth"])
app.include_router(chat_router, prefix="/api", tags=["chat"])
app.include_router(tasks_router, prefix="/api", tags=["tasks"])
app.include_router(tags_router, prefix="/api", tags=["tags"])
app.include_router(projects_router, prefix="/api", tags=["projects"])
app.include_router(analytics_router, prefix="/api", tags=["analytics"])
app.include_router(user_router, prefix="/api", tags=["user"])

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0", "service": "backend"}

# Readiness check endpoint
@app.get("/ready")
async def readiness_check():
    """
    Kubernetes readiness probe endpoint.
    Returns 200 if the service is ready to accept traffic.
    """
    # Add any readiness checks here (e.g., database connectivity)
    return {"status": "ready", "version": "1.0.0", "service": "backend"}

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to Todo Intelligence Platform API",
        "version": "1.0.0",
        "endpoints": [
            "/health",
            "/api/{user_id}/chat",
            "/api/{user_id}/tasks",
            "/api/{user_id}/tasks/{task_id}"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )