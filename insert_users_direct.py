"""
Direct script to insert users into existing database.
This script assumes tables already exist and just inserts users.
"""
import sys
from database import db
from auth import get_password_hash

def insert_users():
    """Insert test users into the database."""
    try:
        # Connect to database
        print("Connecting to database...")
        db.connect()
        
        # Check if users table exists
        check_table_query = """
        SELECT COUNT(*) as table_exists
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_NAME = 'users'
        """
        result = db.execute_query(check_table_query)
        
        if not result or result[0]['table_exists'] == 0:
            print("ERROR: 'users' table does not exist!")
            print("Please run the database initialization first or create the table manually.")
            return False
        
        # Generate password hashes
        print("Generating password hashes...")
        testuser_hash = get_password_hash("testpass")
        uploader_hash = get_password_hash("uploaderpass")
        
        # Check if users already exist
        check_user_query = "SELECT id_usuario FROM users WHERE username = ?"
        
        # Insert testuser (admin)
        existing = db.execute_query(check_user_query, ("testuser",))
        if existing:
            print("User 'testuser' already exists. Updating password...")
            update_query = """
            UPDATE users 
            SET password_hash = ?, role = 'admin'
            WHERE username = ?
            """
            db.execute_non_query(update_query, (testuser_hash, "testuser"))
            print("✓ User 'testuser' updated successfully!")
        else:
            print("Creating user 'testuser'...")
            insert_query = """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """
            db.execute_non_query(insert_query, ("testuser", testuser_hash, "admin"))
            print("✓ User 'testuser' created successfully!")
        
        # Insert uploader user
        existing = db.execute_query(check_user_query, ("uploader",))
        if existing:
            print("User 'uploader' already exists. Updating password...")
            update_query = """
            UPDATE users 
            SET password_hash = ?, role = 'uploader'
            WHERE username = ?
            """
            db.execute_non_query(update_query, (uploader_hash, "uploader"))
            print("✓ User 'uploader' updated successfully!")
        else:
            print("Creating user 'uploader'...")
            insert_query = """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """
            db.execute_non_query(insert_query, ("uploader", uploader_hash, "uploader"))
            print("✓ User 'uploader' created successfully!")
        
        print("\n" + "="*50)
        print("User credentials:")
        print("="*50)
        print("Admin User:")
        print("  Username: testuser")
        print("  Password: testpass")
        print("  Role: admin")
        print("\nUploader User:")
        print("  Username: uploader")
        print("  Password: uploaderpass")
        print("  Role: uploader")
        print("="*50)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nPlease check:")
        print("1. SQL Server is running")
        print("2. Database connection details in .env file are correct")
        print("3. The 'users' table exists in your database")
        return False
    finally:
        db.disconnect()

if __name__ == "__main__":
    success = insert_users()
    sys.exit(0 if success else 1)

