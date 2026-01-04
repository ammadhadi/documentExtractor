"""
Script to create a test user in the database.
"""
import sys
from database import db, init_database
from auth import get_password_hash

def create_test_user():
    """Create a test user with admin role."""
    try:
        # Initialize database tables
        print("Initializing database...")
        init_database()
        
        # Connect to database
        db.connect()
        
        # Check if user already exists
        check_query = "SELECT id_usuario FROM users WHERE username = ?"
        existing = db.execute_query(check_query, ("testuser",))
        
        if existing:
            print("User 'testuser' already exists. Updating password...")
            update_query = """
            UPDATE users 
            SET password_hash = ?, role = 'admin'
            WHERE username = ?
            """
            password_hash = get_password_hash("testpass")
            db.execute_non_query(update_query, (password_hash, "testuser"))
            print("User updated successfully!")
        else:
            # Create new user
            print("Creating test user...")
            insert_query = """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """
            password_hash = get_password_hash("testpass")
            db.execute_non_query(insert_query, ("testuser", password_hash, "admin"))
            print("User created successfully!")
        
        print("\nTest user credentials:")
        print("Username: testuser")
        print("Password: testpass")
        print("Role: admin")
        
        # Also create an uploader user
        check_uploader = db.execute_query(check_query, ("uploader",))
        if not check_uploader:
            password_hash_uploader = get_password_hash("uploaderpass")
            db.execute_non_query(insert_query, ("uploader", password_hash_uploader, "uploader"))
            print("\nUploader user created:")
            print("Username: uploader")
            print("Password: uploaderpass")
            print("Role: uploader")
        
    except Exception as e:
        print(f"Error creating user: {str(e)}")
        sys.exit(1)
    finally:
        db.disconnect()

if __name__ == "__main__":
    create_test_user()

