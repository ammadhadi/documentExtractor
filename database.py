"""
Database connection and utilities for SQL Server.
"""
import pyodbc
from typing import Optional, List, Dict, Any
import logging
from config import settings

logger = logging.getLogger(__name__)


class Database:
    """SQL Server database connection handler."""
    
    def __init__(self):
        self.connection_string = self._build_connection_string()
        self.connection: Optional[pyodbc.Connection] = None
    
    def _build_connection_string(self) -> str:
        """Build SQL Server connection string."""
        # For named instances (containing \), don't include port
        # Named instances use dynamic ports
        if '\\' in settings.sql_server_host:
            # Named instance - don't specify port
            server = settings.sql_server_host
        else:
            # Default instance - include port
            server = f"{settings.sql_server_host},{settings.sql_server_port}"
        
        return (
            f"DRIVER={{{settings.sql_server_driver}}};"
            f"SERVER={server};"
            f"DATABASE={settings.sql_server_database};"
            f"UID={settings.sql_server_user};"
            f"PWD={settings.sql_server_password};"
            f"TrustServerCertificate=yes;"
        )
    
    def connect(self):
        """Establish database connection."""
        try:
            # Close existing connection if any
            if self.connection:
                try:
                    self.connection.close()
                except:
                    pass
            self.connection = pyodbc.connect(self.connection_string)
            logger.info("Database connection established")
        except Exception as e:
            logger.error(f"Database connection failed: {str(e)}")
            raise
    
    def disconnect(self):
        """Close database connection."""
        if self.connection:
            try:
                self.connection.close()
                logger.info("Database connection closed")
            except:
                pass
            finally:
                self.connection = None
    
    def _is_connection_valid(self) -> bool:
        """Check if the connection is still valid."""
        if not self.connection:
            return False
        try:
            # Try to execute a simple query to check connection
            cursor = self.connection.cursor()
            cursor.execute("SELECT 1")
            cursor.close()
            return True
        except:
            return False
    
    def _ensure_connection(self):
        """Ensure we have a valid database connection."""
        if not self._is_connection_valid():
            if self.connection:
                try:
                    self.connection.close()
                except:
                    pass
                self.connection = None
            self.connect()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results."""
        # Ensure we have a valid connection
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Handle case where query returns no columns (e.g., INSERT with OUTPUT)
            if cursor.description:
                columns = [column[0] for column in cursor.description]
                results = []
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
            else:
                # For queries without result sets, return empty list
                results = []
            
            cursor.close()
            return results
        except pyodbc.ProgrammingError as e:
            # Connection might be closed, try to reconnect once
            if "closed" in str(e).lower() or "connection" in str(e).lower():
                logger.warning("Connection was closed, attempting to reconnect...")
                self._ensure_connection()
                # Retry the query
                cursor = self.connection.cursor()
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                if cursor.description:
                    columns = [column[0] for column in cursor.description]
                    results = []
                    for row in cursor.fetchall():
                        results.append(dict(zip(columns, row)))
                else:
                    results = []
                cursor.close()
                return results
            else:
                logger.error(f"Query execution failed: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            raise
    
    def execute_non_query(self, query: str, params: Optional[tuple] = None):
        """Execute INSERT, UPDATE, DELETE queries."""
        # Ensure we have a valid connection
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            cursor.close()
        except pyodbc.ProgrammingError as e:
            # Connection might be closed, try to reconnect once
            if "closed" in str(e).lower() or "connection" in str(e).lower():
                logger.warning("Connection was closed, attempting to reconnect...")
                self._ensure_connection()
                # Retry the query
                cursor = self.connection.cursor()
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                self.connection.commit()
                cursor.close()
            else:
                self.connection.rollback()
                logger.error(f"Non-query execution failed: {str(e)}")
                raise
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Non-query execution failed: {str(e)}")
            raise
    
    def execute_many(self, query: str, params_list: List[tuple]):
        """Execute bulk insert operations."""
        # Ensure we have a valid connection
        self._ensure_connection()
        
        try:
            cursor = self.connection.cursor()
            cursor.executemany(query, params_list)
            self.connection.commit()
            cursor.close()
        except pyodbc.ProgrammingError as e:
            # Connection might be closed, try to reconnect once
            if "closed" in str(e).lower() or "connection" in str(e).lower():
                logger.warning("Connection was closed, attempting to reconnect...")
                self._ensure_connection()
                # Retry the query
                cursor = self.connection.cursor()
                cursor.executemany(query, params_list)
                self.connection.commit()
                cursor.close()
            else:
                self.connection.rollback()
                logger.error(f"Bulk execution failed: {str(e)}")
                raise
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Bulk execution failed: {str(e)}")
            raise


# Global database instance
db = Database()


def init_database():
    """Initialize database tables if they don't exist."""
    create_users_table = """
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='users' AND xtype='U')
    CREATE TABLE users (
        id_usuario INT PRIMARY KEY IDENTITY(1,1),
        username NVARCHAR(100) UNIQUE NOT NULL,
        password_hash NVARCHAR(255) NOT NULL,
        role NVARCHAR(50) NOT NULL,
        created_at DATETIME DEFAULT GETDATE()
    )
    """
    
    create_file_uploads_table = """
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='file_uploads' AND xtype='U')
    CREATE TABLE file_uploads (
        id INT PRIMARY KEY IDENTITY(1,1),
        filename NVARCHAR(255) NOT NULL,
        s3_key NVARCHAR(500) NOT NULL,
        uploaded_by INT NOT NULL,
        uploaded_at DATETIME DEFAULT GETDATE(),
        validation_results NVARCHAR(MAX),
        param1 NVARCHAR(500),
        param2 NVARCHAR(500),
        FOREIGN KEY (uploaded_by) REFERENCES users(id_usuario)
    )
    """
    
    create_csv_data_table = """
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='csv_data' AND xtype='U')
    CREATE TABLE csv_data (
        id INT PRIMARY KEY IDENTITY(1,1),
        file_upload_id INT NOT NULL,
        row_number INT NOT NULL,
        data_json NVARCHAR(MAX) NOT NULL,
        is_valid BIT DEFAULT 1,
        validation_errors NVARCHAR(MAX),
        FOREIGN KEY (file_upload_id) REFERENCES file_uploads(id)
    )
    """
    
    create_documents_table = """
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='documents' AND xtype='U')
    CREATE TABLE documents (
        id INT PRIMARY KEY IDENTITY(1,1),
        filename NVARCHAR(255) NOT NULL,
        file_type NVARCHAR(10) NOT NULL,
        s3_key NVARCHAR(500) NOT NULL,
        document_type NVARCHAR(50) NOT NULL,
        uploaded_by INT NOT NULL,
        uploaded_at DATETIME DEFAULT GETDATE(),
        extracted_data NVARCHAR(MAX),
        classification_confidence FLOAT,
        FOREIGN KEY (uploaded_by) REFERENCES users(id_usuario)
    )
    """
    
    create_events_table = """
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='events' AND xtype='U')
    CREATE TABLE events (
        id INT PRIMARY KEY IDENTITY(1,1),
        event_type NVARCHAR(50) NOT NULL,
        event_description NVARCHAR(MAX) NOT NULL,
        created_by INT,
        created_at DATETIME DEFAULT GETDATE(),
        metadata NVARCHAR(MAX),
        FOREIGN KEY (created_by) REFERENCES users(id_usuario)
    )
    """
    
    try:
        db.connect()
        db.execute_non_query(create_users_table)
        db.execute_non_query(create_file_uploads_table)
        db.execute_non_query(create_csv_data_table)
        db.execute_non_query(create_documents_table)
        db.execute_non_query(create_events_table)
        logger.info("Database tables initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        raise
    finally:
        db.disconnect()

