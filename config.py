"""
Configuration management for the application.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database Configuration
    sql_server_host: str
    sql_server_port: int = 1433
    sql_server_database: str
    sql_server_user: str
    sql_server_password: str
    sql_server_driver: str = "ODBC Driver 17 for SQL Server"
    
    # AWS Configuration
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = "us-east-1"
    s3_bucket_name: str
    
    # JWT Configuration
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 15
    
    # OpenAI Configuration (optional - for document analysis)
    openai_api_key: Optional[str] = None
    
    # AWS Textract Configuration (optional - alternative to OpenAI)
    use_aws_textract: bool = False
    
    # Application Configuration
    api_title: str = "FastAPI Email Sender"
    api_version: str = "1.0.0"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

