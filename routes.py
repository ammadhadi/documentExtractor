"""
API routes for the application.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from typing import Optional
import json
import logging
from datetime import timedelta

from models import (
    LoginRequest, LoginResponse, TokenRenewalRequest, TokenRenewalResponse,
    FileUploadResponse
)
from auth import create_access_token, verify_token, verify_password, get_password_hash
from database import db
from s3_service import s3_service
from csv_validator import CSVValidator
from dependencies import get_current_user, require_role
from config import settings
from event_logger import event_logger

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/login", response_model=LoginResponse, tags=["Authentication"])
async def login(login_data: LoginRequest):
    """
    Login endpoint for anonymous users.
    Returns a JWT token with user information.
    """
    try:
        # Query user from database
        # Database connection is automatically managed by execute_query
        query = "SELECT id_usuario, username, password_hash, role FROM users WHERE username = ?"
        users = db.execute_query(query, (login_data.username,))
        
        if not users:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )
        
        user = users[0]
        
        # Verify password
        if not verify_password(login_data.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )
        
        # Create JWT token
        token_data = {
            "id_usuario": user["id_usuario"],
            "role": user["role"]
        }
        
        expires_delta = timedelta(minutes=settings.jwt_expiration_minutes)
        access_token = create_access_token(data=token_data, expires_delta=expires_delta)
        
        # Log login event
        event_logger.log_event(
            event_type='USER_INTERACTION',
            description=f"User logged in: {login_data.username}",
            user_id=user["id_usuario"],
            metadata={'username': login_data.username, 'role': user["role"]}
        )
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.jwt_expiration_minutes * 60
        )
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Login error: {error_msg}", exc_info=True)
        # Return more specific error message for debugging
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error during login: {error_msg}"
        )


@router.post("/upload", response_model=FileUploadResponse, tags=["File Management"])
async def upload_file(
    file: UploadFile = File(...),
    param1: Optional[str] = Form(None),
    param2: Optional[str] = Form(None),
    current_user: dict = Depends(require_role(["admin", "uploader"]))
):
    """
    File upload endpoint with validation.
    Requires specific role (admin or uploader).
    Uploads file to S3 and stores data in SQL Server.
    """
    try:
        # Read file content
        file_content = await file.read()
        
        # Validate CSV
        validator = CSVValidator()
        df, validation_errors = validator.validate_csv(file_content)
        
        if df.empty and not validation_errors:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CSV file is empty or invalid"
            )
        
        # Upload to S3
        s3_key = s3_service.upload_file(file_content, file.filename)
        
        # Store file upload record in database
        insert_file_query = """
        INSERT INTO file_uploads (filename, s3_key, uploaded_by, validation_results, param1, param2)
        OUTPUT INSERTED.id
        VALUES (?, ?, ?, ?, ?, ?)
        """
        validation_results_json = json.dumps([error.dict() for error in validation_errors])
        file_id = db.execute_query(
            insert_file_query,
            (file.filename, s3_key, current_user["id_usuario"], validation_results_json, param1, param2)
        )[0]["id"]
        
        # Store CSV data in database
        if not df.empty:
            insert_data_query = """
            INSERT INTO csv_data (file_upload_id, row_number, data_json, is_valid, validation_errors)
            VALUES (?, ?, ?, ?, ?)
            """
            
            # Get row-level errors
            row_errors = {}
            for error in validation_errors:
                if error.row_number not in row_errors:
                    row_errors[error.row_number] = []
                row_errors[error.row_number].append(error.dict())
            
            # Prepare bulk insert data
            data_to_insert = []
            for idx, row in df.iterrows():
                row_num = idx + 2  # +2 for header and 0-index
                row_data = row.to_dict()
                row_data_json = json.dumps(row_data)
                is_valid = row_num not in row_errors
                row_validation_errors = json.dumps(row_errors.get(row_num, []))
                
                data_to_insert.append((
                    file_id,
                    row_num,
                    row_data_json,
                    1 if is_valid else 0,
                    row_validation_errors
                ))
            
            # Bulk insert
            if data_to_insert:
                db.execute_many(insert_data_query, data_to_insert)
        
        # Calculate statistics
        total_rows = len(df)
        invalid_rows = len(set(error.row_number for error in validation_errors if error.row_number > 0))
        valid_rows = total_rows - invalid_rows
        
        logger.info(f"File uploaded successfully: {file.filename}, ID: {file_id}")
        
        # Log file upload event
        event_logger.log_event(
            event_type='FILE_UPLOAD',
            description=f"CSV file uploaded: {file.filename}",
            user_id=current_user["id_usuario"],
            metadata={
                'file_id': file_id,
                'filename': file.filename,
                'total_rows': total_rows,
                'valid_rows': valid_rows,
                'invalid_rows': invalid_rows
            }
        )
        
        return FileUploadResponse(
            message="File uploaded and processed successfully",
            file_id=file_id,
            s3_key=s3_key,
            validation_results=validation_errors,
            total_rows=total_rows,
            valid_rows=valid_rows,
            invalid_rows=invalid_rows
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File upload error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing file: {str(e)}"
        )


@router.post("/renew-token", response_model=TokenRenewalResponse, tags=["Authentication"])
async def renew_token(renewal_data: TokenRenewalRequest):
    """
    Token renewal endpoint.
    Generates a new token with additional expiration time.
    Can only be accessed if the original token has not expired.
    """
    try:
        # Verify the existing token (will raise exception if expired)
        payload = verify_token(renewal_data.token)
        
        # Extract user information
        user_id = payload.get("id_usuario")
        role = payload.get("role")
        
        if not user_id or not role:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )
        
        # Create new token with same expiration time
        token_data = {
            "id_usuario": user_id,
            "role": role
        }
        
        expires_delta = timedelta(minutes=settings.jwt_expiration_minutes)
        new_access_token = create_access_token(data=token_data, expires_delta=expires_delta)
        
        # Log token renewal event
        event_logger.log_event(
            event_type='USER_INTERACTION',
            description=f"Token renewed for user ID: {user_id}",
            user_id=user_id,
            metadata={'role': role}
        )
        
        return TokenRenewalResponse(
            access_token=new_access_token,
            token_type="bearer",
            expires_in=settings.jwt_expiration_minutes * 60
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token renewal error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token renewal failed. Token may be expired or invalid."
        )

