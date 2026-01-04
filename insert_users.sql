-- ============================================
-- SQL Script to Insert Test Users
-- Run this in SQL Server Management Studio
-- ============================================

-- First, generate the password hashes by running: python generate_password_hash.py
-- Then copy the generated SQL below, OR use the INSERT statements here:

-- Note: The password hashes below are PLACEHOLDERS
-- You MUST run generate_password_hash.py to get the correct hashes
-- OR use the Python script insert_users_direct.py after updating .env

-- ============================================
-- Option A: If users don't exist, INSERT them
-- ============================================

-- Admin User (testuser / testpass)
IF NOT EXISTS (SELECT 1 FROM users WHERE username = 'testuser')
BEGIN
    INSERT INTO users (username, password_hash, role)
    VALUES (
        'testuser',
        -- REPLACE THIS with hash from generate_password_hash.py
        '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyY5Y5Y5Y5Y',
        'admin'
    );
    PRINT 'Admin user created: testuser / testpass';
END
ELSE
BEGIN
    PRINT 'User testuser already exists';
END

-- Uploader User (uploader / uploaderpass)
IF NOT EXISTS (SELECT 1 FROM users WHERE username = 'uploader')
BEGIN
    INSERT INTO users (username, password_hash, role)
    VALUES (
        'uploader',
        -- REPLACE THIS with hash from generate_password_hash.py
        '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyY5Y5Y5Y5Y',
        'uploader'
    );
    PRINT 'Uploader user created: uploader / uploaderpass';
END
ELSE
BEGIN
    PRINT 'User uploader already exists';
END

-- ============================================
-- IMPORTANT: The hashes above are placeholders!
-- Run: python generate_password_hash.py
-- Then copy the generated SQL statements
-- ============================================
