"""
Script to generate password hashes for manual SQL insertion.
"""
from auth import get_password_hash

def generate_hashes():
    """Generate password hashes for test users."""
    print("Generating password hashes...")
    print("\n" + "="*70)
    print("SQL INSERT Statements (copy and run in SQL Server):")
    print("="*70)
    
    testuser_hash = get_password_hash("testpass")
    uploader_hash = get_password_hash("uploaderpass")
    
    sql = f"""
-- Insert Admin User
IF NOT EXISTS (SELECT 1 FROM users WHERE username = 'testuser')
BEGIN
    INSERT INTO users (username, password_hash, role)
    VALUES ('testuser', '{testuser_hash}', 'admin');
    PRINT 'Admin user created: testuser / testpass';
END
ELSE
BEGIN
    UPDATE users 
    SET password_hash = '{testuser_hash}', role = 'admin'
    WHERE username = 'testuser';
    PRINT 'Admin user updated: testuser / testpass';
END

-- Insert Uploader User
IF NOT EXISTS (SELECT 1 FROM users WHERE username = 'uploader')
BEGIN
    INSERT INTO users (username, password_hash, role)
    VALUES ('uploader', '{uploader_hash}', 'uploader');
    PRINT 'Uploader user created: uploader / uploaderpass';
END
ELSE
BEGIN
    UPDATE users 
    SET password_hash = '{uploader_hash}', role = 'uploader'
    WHERE username = 'uploader';
    PRINT 'Uploader user updated: uploader / uploaderpass';
END
"""
    
    print(sql)
    print("="*70)
    print("\nUser Credentials:")
    print("  Admin:   testuser / testpass")
    print("  Uploader: uploader / uploaderpass")
    print("\nCopy the SQL above and run it in your SQL Server Management Studio")

if __name__ == "__main__":
    generate_hashes()

