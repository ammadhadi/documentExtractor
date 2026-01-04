# Setup Guide - Adding Users to Database

Since you have a new database with empty tables, here are the steps to add test users:

## Step 1: Update .env File

Make sure your `.env` file has the correct database connection details for your NEW database:

```env
SQL_SERVER_HOST=your_server_name_or_ip
SQL_SERVER_PORT=1433
SQL_SERVER_DATABASE=your_new_database_name
SQL_SERVER_USER=your_sql_username
SQL_SERVER_PASSWORD=your_sql_password
SQL_SERVER_DRIVER=ODBC Driver 17 for SQL Server
```

**Common SQL Server host values:**
- `localhost` or `.` - for local SQL Server
- `localhost\SQLEXPRESS` - for SQL Server Express
- `localhost\INSTANCENAME` - for named instance
- IP address - for remote server

## Step 2: Choose One Method

### Method A: Using Python Script (Recommended)

1. Update `.env` with your database details
2. Run the script:
   ```bash
   python insert_users_direct.py
   ```

### Method B: Generate SQL and Run Manually

1. Run this to generate SQL with correct password hashes:
   ```bash
   python generate_password_hash.py
   ```
2. Copy the generated SQL output
3. Run it in SQL Server Management Studio (SSMS)

### Method C: Manual SQL (if you have SSMS access)

1. Run `python generate_password_hash.py` to get password hashes
2. Open SQL Server Management Studio
3. Connect to your database
4. Run the generated SQL statements

## Step 3: Verify Users Were Created

Run this SQL query to verify:
```sql
SELECT id_usuario, username, role FROM users;
```

You should see:
- `testuser` with role `admin`
- `uploader` with role `uploader`

## Test Credentials

After users are created, you can test login with:

**Admin User:**
- Username: `testuser`
- Password: `testpass`
- Role: `admin`

**Uploader User:**
- Username: `uploader`
- Password: `uploaderpass`
- Role: `uploader`

## Troubleshooting

### "Connection refused" error
- Check SQL Server is running
- Verify host/port in `.env`
- For named instances, use format: `hostname\instancename`
- Check Windows Firewall allows SQL Server connections

### "Table doesn't exist" error
- Run `python setup_user.py` first to create tables
- Or manually create the `users` table using the schema in `database.py`

### Still having issues?
- Check the database health: http://localhost:8000/health/db
- Verify your `.env` file has correct values
- Make sure SQL Server authentication is enabled

