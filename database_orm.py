"""
SQLAlchemy database session and ORM utilities.

This module provides database session management using SQLAlchemy ORM,
replacing raw SQL queries with type-safe ORM operations.

Features:
    - Database session management
    - Connection pooling
    - Automatic transaction handling
    - Type-safe queries

Usage:
    from database_orm import get_db, SessionLocal
    from db_models import User
    
    with get_db() as db:
        user = db.query(User).filter(User.username == "testuser").first()
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session, scoped_session
from sqlalchemy.pool import NullPool
from typing import Generator, Optional
import logging
from contextlib import contextmanager

from config import settings
from db_models import Base

logger = logging.getLogger(__name__)


def build_connection_string() -> str:
    """
    Build SQL Server connection string for SQLAlchemy.
    
    Returns:
        str: SQLAlchemy connection string
        
    Notes:
        - Handles named instances (with \)
        - Uses pyodbc driver
        - Includes connection pooling settings
    """
    # For named instances (containing \), don't include port
    if '\\' in settings.sql_server_host:
        server = settings.sql_server_host
    else:
        server = f"{settings.sql_server_host},{settings.sql_server_port}"
    
    connection_string = (
        f"mssql+pyodbc://{settings.sql_server_user}:{settings.sql_server_password}"
        f"@{server}/{settings.sql_server_database}"
        f"?driver={settings.sql_server_driver.replace(' ', '+')}"
        f"&TrustServerCertificate=yes"
    )
    
    return connection_string


# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    build_connection_string(),
    poolclass=NullPool,  # Use NullPool for SQL Server compatibility
    echo=False,  # Set to True for SQL query logging
    pool_pre_ping=True,  # Verify connections before using
    connect_args={
        "timeout": 30,
        "autocommit": False
    }
)


# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False
)


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """
    Database session context manager.
    
    Yields:
        Session: SQLAlchemy database session
        
    Example:
        with get_db() as db:
            user = db.query(User).filter(User.id == 1).first()
            db.commit()
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Database session error: {str(e)}")
        raise
    finally:
        session.close()


def init_database_orm() -> None:
    """
    Initialize database tables using SQLAlchemy.
    
    Creates all tables defined in db_models if they don't exist.
    This replaces the raw SQL table creation with ORM-based initialization.
    
    Raises:
        Exception: If table creation fails
    """
    try:
        logger.info("Initializing database tables with SQLAlchemy...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        raise


def check_connection() -> bool:
    """
    Check database connection health.
    
    Returns:
        bool: True if connection is successful, False otherwise
    """
    try:
        with get_db() as db:
            db.execute("SELECT 1")
            return True
    except Exception as e:
        logger.error(f"Database connection check failed: {str(e)}")
        return False

