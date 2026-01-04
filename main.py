"""
Main FastAPI application.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from config import settings
from database import init_database
from routes import router
from document_routes import router as document_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting application...")
    try:
        init_database()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        # Continue anyway - database might be configured later
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")


# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="FastAPI application with JWT authentication, file upload to S3, and SQL Server integration",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router, prefix="/api/v1")
app.include_router(document_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint."""
    return {
        "message": "FastAPI Email Sender API",
        "version": settings.api_version,
        "status": "running"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/health/db", tags=["Health"])
async def health_check_db():
    """Database health check endpoint."""
    try:
        from database import db
        if not db.connection:
            db.connect()
        
        # Test query
        test_query = "SELECT 1 AS test"
        result = db.execute_query(test_query)
        
        return {
            "status": "healthy",
            "database": "connected",
            "test_query": "success"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }


@app.get("/health/aws", tags=["Health"])
async def health_check_aws():
    """AWS S3 health check endpoint."""
    try:
        from s3_service import s3_service
        import boto3
        from botocore.exceptions import ClientError
        
        # Test credentials by listing buckets
        s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region
        )
        
        # Test credentials
        s3_client.list_buckets()
        
        # Test bucket access
        s3_client.head_bucket(Bucket=settings.s3_bucket_name)
        
        return {
            "status": "healthy",
            "aws": "connected",
            "bucket": settings.s3_bucket_name,
            "region": settings.aws_region
        }
    except ClientError as e:
        error_code = e.response.get('Error', {}).get('Code', 'Unknown')
        return {
            "status": "unhealthy",
            "aws": "error",
            "error_code": error_code,
            "error": str(e)
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "aws": "error",
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

