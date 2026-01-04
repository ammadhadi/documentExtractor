"""
Script to check and fix password hashes in the database.
"""
from database import db
from auth import verify_password, get_password_hash

def check_and_fix_hashes():
    """Check password hashes and rehash if needed."""
    try:
        db.connect()
        
        # Get all users
        users = db.execute_query("SELECT id_usuario, username, password_hash FROM users")
        
        print(f"Found {len(users)} users in database")
        print("="*70)
        
        for user in users:
            user_id = user['id_usuario']
            username = user['username']
            stored_hash = user['password_hash']
            
            print(f"\nUser: {username} (ID: {user_id})")
            print(f"Hash length: {len(stored_hash) if stored_hash else 0} characters")
            print(f"Hash preview: {stored_hash[:50] if stored_hash else 'None'}...")
            
            # Check if hash looks valid (bcrypt hashes start with $2a$, $2b$, or $2y$)
            if stored_hash and stored_hash.startswith('$2'):
                print("✓ Hash format looks valid (bcrypt)")
            else:
                print("⚠ Hash format may be invalid")
                # Rehash with known passwords
                if username == 'testuser':
                    new_hash = get_password_hash('testpass')
                    update_query = "UPDATE users SET password_hash = ? WHERE id_usuario = ?"
                    db.execute_non_query(update_query, (new_hash, user_id))
                    print(f"✓ Rehashed password for 'testuser'")
                elif username == 'uploader':
                    new_hash = get_password_hash('uploaderpass')
                    update_query = "UPDATE users SET password_hash = ? WHERE id_usuario = ?"
                    db.execute_non_query(update_query, (new_hash, user_id))
                    print(f"✓ Rehashed password for 'uploader'")
        
        print("\n" + "="*70)
        print("Password hash check complete!")
        
    except Exception as e:
        print(f"Error: {str(e)}")
    finally:
        db.disconnect()

if __name__ == "__main__":
    check_and_fix_hashes()

