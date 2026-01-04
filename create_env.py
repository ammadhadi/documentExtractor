"""
Helper script to create .env file from template.
"""
import os

env_template = """# Database Configuration
SQL_SERVER_HOST=localhost
SQL_SERVER_PORT=1433
SQL_SERVER_DATABASE=your_database
SQL_SERVER_USER=your_user
SQL_SERVER_PASSWORD=your_password
SQL_SERVER_DRIVER=ODBC Driver 17 for SQL Server

# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1
S3_BUCKET_NAME=your-bucket-name

# JWT Configuration
JWT_SECRET_KEY=your-secret-key-change-this-in-production-use-a-strong-random-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=15

# OpenAI Configuration (optional - for document analysis)
OPENAI_API_KEY=your-openai-api-key-here

# Application Configuration
API_TITLE=FastAPI Email Sender
API_VERSION=1.0.0
"""

def create_env_file():
    """Create .env file if it doesn't exist."""
    if os.path.exists('.env'):
        print(".env file already exists. Skipping creation.")
        print("If you want to recreate it, please delete the existing .env file first.")
        return
    
    try:
        with open('.env', 'w') as f:
            f.write(env_template)
        print("✅ .env file created successfully!")
        print("\n⚠️  IMPORTANT: Please update the .env file with your actual configuration values:")
        print("   - SQL Server connection details")
        print("   - AWS credentials and S3 bucket name")
        print("   - JWT secret key (use a strong random key in production)")
        print("\nAfter updating .env, run: python setup_user.py")
    except Exception as e:
        print(f"❌ Error creating .env file: {str(e)}")

if __name__ == "__main__":
    create_env_file()

