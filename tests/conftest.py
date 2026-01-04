"""
Pytest configuration and fixtures.

This module provides shared fixtures and configuration for all tests.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import Generator
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from database_orm import Base, get_db
from db_models import User
from auth import get_password_hash


# Test database URL (use in-memory SQLite for testing)
TEST_DATABASE_URL = "sqlite:///./test.db"


@pytest.fixture(scope="function")
def test_db() -> Generator:
    """
    Create a test database session.
    
    Yields:
        Session: Test database session
        
    Notes:
        - Uses in-memory SQLite for fast tests
        - Creates all tables before test
        - Drops all tables after test
    """
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    Base.metadata.create_all(bind=engine)
    
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    
    yield TestingSessionLocal()
    
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest.fixture
def client(test_db) -> TestClient:
    """
    Create a test client for FastAPI.
    
    Args:
        test_db: Test database session fixture
        
    Returns:
        TestClient: FastAPI test client
    """
    return TestClient(app)


@pytest.fixture
def test_user(test_db) -> User:
    """
    Create a test user in the database.
    
    Args:
        test_db: Test database session
        
    Returns:
        User: Created test user
    """
    user = User(
        username="testuser",
        password_hash=get_password_hash("testpass"),
        role="admin"
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    return user


@pytest.fixture
def auth_headers(client, test_user) -> dict:
    """
    Get authentication headers for test user.
    
    Args:
        client: Test client
        test_user: Test user fixture
        
    Returns:
        dict: Authorization headers with JWT token
    """
    response = client.post("/api/v1/login", json={
        "username": "testuser",
        "password": "testpass"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

