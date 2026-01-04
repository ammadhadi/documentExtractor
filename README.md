# FastAPI Email Sender Application

A RESTful API application built with FastAPI that provides authentication, file upload with validation, and integration with AWS S3 and SQL Server.

## Features

- **JWT Authentication**: Secure login with JWT tokens (15-minute expiration)
- **File Upload & Validation**: Upload CSV files to AWS S3 with comprehensive validation
- **SQL Server Integration**: Store file metadata and data in SQL Server
- **Token Renewal**: Renew JWT tokens before expiration
- **Role-Based Access Control**: Protect endpoints with role-based authorization

## API Endpoints

### 1. Login API
- **Endpoint**: `POST /api/v1/login`
- **Description**: Allows anonymous users to log in and receive a JWT token
- **Request Body**:
  ```json
  {
    "username": "string",
    "password": "string"
  }
  ```
- **Response**: JWT token with `id_usuario`, `role`, and 15-minute expiration

### 2. File Upload and Validation API
- **Endpoint**: `POST /api/v1/upload`
- **Description**: Upload CSV file to S3, store in SQL Server, and validate
- **Authentication**: Required (Bearer token with `admin` or `uploader` role)
- **Request**: Multipart form data
  - `file`: CSV file
  - `param1`: Optional parameter
  - `param2`: Optional parameter
- **Response**: Upload status, validation results, and statistics

### 3. Token Renewal API
- **Endpoint**: `POST /api/v1/renew-token`
- **Description**: Renew JWT token if original token hasn't expired
- **Request Body**:
  ```json
  {
    "token": "string"
  }
  ```
- **Response**: New JWT token with extended expiration

## Setup Instructions

### Prerequisites

- Python 3.8+
- SQL Server (with ODBC Driver 17 for SQL Server)
- AWS Account with S3 bucket
- Git (for version control)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd fastp
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   Create a `.env` file in the root directory:
   ```env
   # Database Configuration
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
   JWT_SECRET_KEY=your-secret-key-change-this-in-production
   JWT_ALGORITHM=HS256
   JWT_EXPIRATION_MINUTES=15

   # Application Configuration
   API_TITLE=FastAPI Email Sender
   API_VERSION=1.0.0
   ```

5. **Create test user**:
   Run the setup script to create a test user:
   ```bash
   python setup_user.py
   ```

6. **Run the application**:
   ```bash
   uvicorn main:app --reload
   ```

   Or use Python directly:
   ```bash
   python main.py
   ```

7. **Access API documentation**:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Project Structure

```
fastp/
├── main.py                 # FastAPI application entry point
├── config.py               # Configuration management
├── database.py             # SQL Server connection and utilities
├── auth.py                 # JWT authentication utilities
├── models.py               # Pydantic models
├── routes.py               # API route handlers
├── dependencies.py         # FastAPI dependencies
├── s3_service.py           # AWS S3 service
├── csv_validator.py        # CSV validation logic
├── setup_user.py           # User setup script
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore file
└── README.md              # This file
```

## Database Schema

The application automatically creates the following tables:

- **users**: User accounts with authentication
- **file_uploads**: Metadata for uploaded files
- **csv_data**: Processed CSV data rows

## CSV Validation

The file upload endpoint performs the following validations:

- Empty file detection
- Missing required columns
- Empty values in rows
- Duplicate row detection
- Type validation (numeric fields)

## Security Considerations

- JWT tokens are signed with a secret key
- Passwords are hashed using bcrypt
- Role-based access control for protected endpoints
- Token expiration (15 minutes by default)
- SQL injection protection via parameterized queries

## Testing

### Example: Login
```bash
curl -X POST "http://localhost:8000/api/v1/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass"}'
```

### Example: Upload File (with token)
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@data.csv" \
  -F "param1=value1" \
  -F "param2=value2"
```

### Example: Renew Token
```bash
curl -X POST "http://localhost:8000/api/v1/renew-token" \
  -H "Content-Type: application/json" \
  -d '{"token": "YOUR_TOKEN"}'
```

## Version Control

This project uses Git for version control. All commits are documented and include:
- Feature implementations
- Bug fixes
- AI-assisted changes (when applicable)

## License

This project is developed for assessment purposes.

## Notes

- Ensure SQL Server ODBC Driver 17 is installed
- Configure AWS credentials with appropriate S3 permissions
- Use strong JWT secret keys in production
- Adjust CORS settings for production deployment

