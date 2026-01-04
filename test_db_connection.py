"""
Simple script to test SQL Server database connection.
"""
import sys
from database import db
from config import settings

def test_connection():
    """Test database connection and display connection details."""
    print("="*70)
    print("SQL Server Connection Test")
    print("="*70)
    print(f"\nConnection Details:")
    print(f"  Host: {settings.sql_server_host}")
    print(f"  Port: {settings.sql_server_port}")
    print(f"  Database: {settings.sql_server_database}")
    print(f"  User: {settings.sql_server_user}")
    print(f"  Driver: {settings.sql_server_driver}")
    print(f"\nAttempting to connect...")
    
    try:
        # Try to connect
        db.connect()
        print("✅ Connection successful!")
        
        # Test a simple query
        print("\nTesting query execution...")
        test_query = "SELECT @@VERSION AS sql_version, DB_NAME() AS current_database, GETDATE() AS server_time"
        result = db.execute_query(test_query)
        
        if result:
            print("✅ Query executed successfully!")
            print(f"\nDatabase Information:")
            print(f"  Current Database: {result[0].get('current_database', 'N/A')}")
            print(f"  Server Time: {result[0].get('server_time', 'N/A')}")
            sql_version = result[0].get('sql_version', 'N/A')
            if isinstance(sql_version, str):
                # Show first line of version
                version_line = sql_version.split('\n')[0] if '\n' in sql_version else sql_version
                print(f"  SQL Server Version: {version_line[:80]}...")
        
        # Check if users table exists
        print("\nChecking for 'users' table...")
        check_table_query = """
        SELECT COUNT(*) as table_exists
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_NAME = 'users'
        """
        table_result = db.execute_query(check_table_query)
        
        if table_result and table_result[0]['table_exists'] > 0:
            print("✅ 'users' table exists!")
            
            # Count users
            count_query = "SELECT COUNT(*) as user_count FROM users"
            count_result = db.execute_query(count_query)
            user_count = count_result[0]['user_count'] if count_result else 0
            print(f"  Number of users in table: {user_count}")
        else:
            print("⚠️  'users' table does NOT exist!")
            print("   Run 'python setup_user.py' to create tables")
        
        print("\n" + "="*70)
        print("✅ All tests passed! Database connection is working.")
        print("="*70)
        return True
        
    except Exception as e:
        print(f"\n❌ Connection failed!")
        print(f"\nError Details:")
        print(f"  {str(e)}")
        print("\n" + "="*70)
        print("Troubleshooting Tips:")
        print("="*70)
        print("1. Check if SQL Server is running")
        print("2. Verify connection details in .env file:")
        print(f"   - Host: {settings.sql_server_host}")
        print(f"   - Port: {settings.sql_server_port}")
        print(f"   - Database: {settings.sql_server_database}")
        print("3. For named instances, use format: hostname\\instancename")
        print("4. Check Windows Firewall allows SQL Server connections")
        print("5. Verify SQL Server authentication is enabled")
        print("6. Test connection in SQL Server Management Studio first")
        print("="*70)
        return False
    finally:
        try:
            db.disconnect()
        except:
            pass

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)

