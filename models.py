"""
Pydantic models for request/response validation.
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime


class LoginRequest(BaseModel):
    """Login request model."""
    username: str
    password: str


class LoginResponse(BaseModel):
    """Login response model."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class TokenRenewalRequest(BaseModel):
    """Token renewal request model."""
    token: str


class TokenRenewalResponse(BaseModel):
    """Token renewal response model."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class ValidationError(BaseModel):
    """Validation error model."""
    row_number: int
    field: Optional[str] = None
    error_type: str
    message: str


class FileUploadResponse(BaseModel):
    """File upload response model."""
    message: str
    file_id: int
    s3_key: str
    validation_results: List[ValidationError]
    total_rows: int
    valid_rows: int
    invalid_rows: int


class TokenPayload(BaseModel):
    """JWT token payload model."""
    id_usuario: int
    role: str
    exp: int
    iat: int


class DocumentUploadResponse(BaseModel):
    """Document upload response model."""
    document_id: int
    filename: str
    file_type: str
    document_type: str
    classification_confidence: float
    extracted_data: Dict[str, Any]
    s3_key: str
    message: str


class EventResponse(BaseModel):
    """Event response model."""
    id: int
    event_type: str
    event_description: str
    created_by: Optional[int] = None
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class EventFilterRequest(BaseModel):
    """Event filter request model."""
    event_type: Optional[str] = None
    description_filter: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: int = 100

