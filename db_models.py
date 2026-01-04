"""
SQLAlchemy ORM models for database tables.

This module defines all database models using SQLAlchemy ORM,
replacing raw SQL queries with object-relational mapping for better
code maintainability and type safety.

Models:
    - User: User accounts with authentication
    - FileUpload: CSV file upload metadata
    - CSVData: Processed CSV data rows
    - Document: Document uploads and analysis results
    - Event: Application event logs
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    """
    User model representing application users.
    
    Attributes:
        id_usuario (int): Primary key, auto-incrementing user ID
        username (str): Unique username for login
        password_hash (str): Bcrypt hashed password
        role (str): User role (admin, uploader, etc.)
        created_at (datetime): Account creation timestamp
        
    Relationships:
        file_uploads: List of FileUpload records created by this user
        documents: List of Document records uploaded by this user
        events: List of Event records created by this user
    """
    __tablename__ = 'users'
    
    id_usuario = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    file_uploads = relationship("FileUpload", back_populates="user")
    documents = relationship("Document", back_populates="user")
    events = relationship("Event", back_populates="user")
    
    def __repr__(self) -> str:
        return f"<User(id={self.id_usuario}, username='{self.username}', role='{self.role}')>"


class FileUpload(Base):
    """
    File upload model for CSV file metadata.
    
    Attributes:
        id (int): Primary key, auto-incrementing upload ID
        filename (str): Original filename
        s3_key (str): S3 storage key/path
        uploaded_by (int): Foreign key to User.id_usuario
        uploaded_at (datetime): Upload timestamp
        validation_results (str): JSON string of validation errors
        param1 (str): Optional parameter 1
        param2 (str): Optional parameter 2
        
    Relationships:
        user: User who uploaded the file
        csv_data: List of CSVData rows from this upload
    """
    __tablename__ = 'file_uploads'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    s3_key = Column(String(500), nullable=False, index=True)
    uploaded_by = Column(Integer, ForeignKey('users.id_usuario'), nullable=False, index=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    validation_results = Column(Text)
    param1 = Column(String(500))
    param2 = Column(String(500))
    
    # Relationships
    user = relationship("User", back_populates="file_uploads")
    csv_data = relationship("CSVData", back_populates="file_upload", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<FileUpload(id={self.id}, filename='{self.filename}')>"


class CSVData(Base):
    """
    CSV data model for storing processed CSV rows.
    
    Attributes:
        id (int): Primary key, auto-incrementing row ID
        file_upload_id (int): Foreign key to FileUpload.id
        row_number (int): Row number in original CSV (1-indexed)
        data_json (str): JSON string of row data
        is_valid (bool): Whether the row passed validation
        validation_errors (str): JSON string of validation errors for this row
        
    Relationships:
        file_upload: FileUpload this row belongs to
    """
    __tablename__ = 'csv_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_upload_id = Column(Integer, ForeignKey('file_uploads.id'), nullable=False, index=True)
    row_number = Column(Integer, nullable=False)
    data_json = Column(Text, nullable=False)
    is_valid = Column(Boolean, default=True, nullable=False)
    validation_errors = Column(Text)
    
    # Relationships
    file_upload = relationship("FileUpload", back_populates="csv_data")
    
    def __repr__(self) -> str:
        return f"<CSVData(id={self.id}, file_upload_id={self.file_upload_id}, row_number={self.row_number})>"


class Document(Base):
    """
    Document model for uploaded and analyzed documents.
    
    Attributes:
        id (int): Primary key, auto-incrementing document ID
        filename (str): Original filename
        file_type (str): File extension (pdf, jpg, png)
        s3_key (str): S3 storage key/path
        document_type (str): Classification (Invoice or Information)
        uploaded_by (int): Foreign key to User.id_usuario
        uploaded_at (datetime): Upload timestamp
        extracted_data (str): JSON string of extracted data
        classification_confidence (float): Confidence score (0.0-1.0)
        
    Relationships:
        user: User who uploaded the document
    """
    __tablename__ = 'documents'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False, index=True)
    file_type = Column(String(10), nullable=False)
    s3_key = Column(String(500), nullable=False, index=True)
    document_type = Column(String(50), nullable=False, index=True)
    uploaded_by = Column(Integer, ForeignKey('users.id_usuario'), nullable=False, index=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    extracted_data = Column(Text)
    classification_confidence = Column(Float)
    
    # Relationships
    user = relationship("User", back_populates="documents")
    
    def __repr__(self) -> str:
        return f"<Document(id={self.id}, filename='{self.filename}', type='{self.document_type}')>"


class Event(Base):
    """
    Event model for application event logging.
    
    Attributes:
        id (int): Primary key, auto-incrementing event ID
        event_type (str): Type of event (Document Upload, AI, User Interaction, etc.)
        event_description (str): Event description
        created_by (int): Foreign key to User.id_usuario (nullable)
        created_at (datetime): Event timestamp
        metadata (str): JSON string of additional event metadata
        
    Relationships:
        user: User who triggered the event (if applicable)
    """
    __tablename__ = 'events'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String(50), nullable=False, index=True)
    event_description = Column(Text, nullable=False)
    created_by = Column(Integer, ForeignKey('users.id_usuario'), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    metadata = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="events")
    
    def __repr__(self) -> str:
        return f"<Event(id={self.id}, type='{self.event_type}', created_at='{self.created_at}')>"

