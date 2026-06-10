import sqlite3
import hashlib
import os
import secrets
from datetime import datetime


# --- Database setup ---
def create_user_table():
    """Create user tables with enhanced schema"""
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    create_file_tracking_table()

    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT,
                    salt TEXT,
                    email TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )''')

    
    # File tracking table
    c.execute('''CREATE TABLE IF NOT EXISTS file_tracking (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    filename TEXT,
                    file_hash TEXT,
                    encrypted_filename TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    shared_with TEXT,
                    FOREIGN KEY (username) REFERENCES users (username)
                )''')
    
    # Audit log table
    c.execute('''CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    action TEXT,
                    details TEXT,
                    status TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (username) REFERENCES users (username)
                )''')
    
    conn.commit()
    conn.close()


def generate_salt():
    """Generate a random salt for password hashing"""
    return secrets.token_hex(32)


def hash_password(password, salt):
    """Hash password using SHA-512 with salt"""
    return hashlib.sha512((password + salt).encode()).hexdigest()


def verify_password_strength(password):
    """Verify password meets security requirements"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    
    if len(password) > 100:
        return False, "Password must be less than 100 characters"
    
    return True, "Password is strong enough"


# --- Register user ---
def register_user(username, password, email):
    """Register a new user with enhanced security and validation"""
    create_user_table()
    
    # Validate username
    if not username or not password or not email:
        return False, "Username, password, and email cannot be empty"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    
    if len(username) > 30:
        return False, "Username must be less than 30 characters long"
    
    # Check if username contains only alphanumeric characters
    if not username.isalnum():
        return False, "Username must contain only letters and numbers"
    
    # Validate email format
    if "@" not in email or "." not in email:
        return False, "Please enter a valid email address"
    
    # Validate password
    if not password:
        return False, "Password cannot be empty"
    
    strength_ok, strength_msg = verify_password_strength(password)
    if not strength_ok:
        return False, strength_msg
    
    # Generate hash
    salt = generate_salt()
    password_hash = hash_password(password, salt)
    
    # Insert into database
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("INSERT INTO users (username, password_hash, salt, email) VALUES (?, ?, ?, ?)",
                  (username, password_hash, salt, email))
        conn.commit()
        
        # Log the registration
        log_audit(username, "REGISTER", "User account created successfully")
        
        return True, f"User '{username}' registered successfully!"
    
    except sqlite3.IntegrityError:
        conn.close()
        return False, f"Username '{username}' already exists!"
    
    except Exception as e:
        conn.close()
        return False, f"Registration failed: {str(e)}"
    
    finally:
        if conn:
            conn.close()


# --- Login user ---
def login_user(username, password):
    """Authenticate user with enhanced security"""
    if not username or not password:
        return False, "Username and password are required"
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("SELECT password_hash, salt, is_active FROM users WHERE username=?", (username,))
        row = c.fetchone()
        
        if not row:
            log_audit(username, "LOGIN_FAILED", "User not found")
            return False, "User not found"
        
        stored_hash, salt, is_active = row
        
        if not is_active:
            log_audit(username, "LOGIN_FAILED", "Account is deactivated")
            return False, "Account is deactivated"
        
        # Verify password
        if stored_hash == hash_password(password, salt):
            # Update last login timestamp
            c.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE username = ?", (username,))
            conn.commit()
            
            log_audit(username, "LOGIN_SUCCESS", "User logged in successfully")
            return True, "Login successful"
        
        else:
            log_audit(username, "LOGIN_FAILED", "Invalid password provided")
            return False, "Invalid password"
    
    except Exception as e:
        return False, f"Login error: {str(e)}"
    
    finally:
        conn.close()


def create_file_tracking_table():
    """Create file_tracking table if it doesn't exist"""
    try:
        conn = sqlite3.connect("database/sfs.db")
        c = conn.cursor()
        
        c.execute("""
            CREATE TABLE IF NOT EXISTS file_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                filename TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                encrypted_filename TEXT NOT NULL,
                shared_with TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
        print("✅ file_tracking table ready")
        
    except Exception as e:
        print(f"❌ Error creating table: {e}")



def get_user_public_key(username):
    """Get user's public key path"""
    key_path = f"keys/{username}_public.pem"
    
    # Ensure key exists, return path
    if os.path.exists(key_path):
        return key_path
    else:
        return None


def get_user_private_key(username):
    """Get user's private key path"""
    key_path = f"keys/{username}_private.pem"
    
    # Ensure key exists, return path
    if os.path.exists(key_path):
        return key_path
    else:
        return None


def user_exists(username):
    """Check if a user exists in the database"""
    create_user_table()
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE username=?", (username,))
    result = c.fetchone()
    conn.close()
    
    return result is not None


def get_user_info(username):
    """Get user account information"""
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    c.execute("SELECT username, created_at, last_login, is_active FROM users WHERE username=?", (username,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            "username": result[0],
            "created_at": result[1],
            "last_login": result[2],
            "is_active": result[3]
        }
    return None

def get_user_email(username):
    """Get user's email address"""
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    c.execute("SELECT email FROM users WHERE username=?", (username,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None


# --- File tracking ---
def get_user_files(username):
    """Retrieve all files for a specific user"""
    try:
        conn = sqlite3.connect("database/sfs.db")
        c = conn.cursor()
        
        # Don't select timestamp if column doesn't exist
        c.execute("""
            SELECT filename, file_hash, encrypted_filename, shared_with
            FROM file_tracking
            WHERE username = ?
            ORDER BY id DESC
        """, (username,))
        
        files = c.fetchall()
        conn.close()
        
        print(f"✅ Found {len(files)} files for user '{username}'")
        return files
        
    except Exception as e:
        print(f"❌ Error fetching files: {e}")
        return []




def add_file_record(username, filename, file_hash, encrypted_filename, shared_with=None):
    """Add a file record to the database"""
    create_user_table()
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("""INSERT INTO file_tracking 
                    (username, filename, file_hash, encrypted_filename, shared_with) 
                    VALUES (?, ?, ?, ?, ?)""",
                 (username, filename, file_hash, encrypted_filename, shared_with))
        conn.commit()
        
        # Log the file operation
        log_audit(username, "FILE_ENCRYPTED", f"File '{filename}' encrypted and shared with {shared_with}")
        
        return True, "File record added successfully"
    
    except Exception as e:
        return False, f"Error adding file record: {str(e)}"
    
    finally:
        conn.close()


def get_file_count(username):
    """Get total number of files for a user"""
    files = get_user_files(username)
    return len(files) if files else 0


def delete_file_record(username, encrypted_filename):
    """Delete a file record from the database"""
    create_user_table()
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("DELETE FROM file_tracking WHERE username = ? AND encrypted_filename = ?",
                 (username, encrypted_filename))
        conn.commit()
        
        log_audit(username, "FILE_DELETED", f"File '{encrypted_filename}' record deleted")
        return True, "File record deleted successfully"
    
    except Exception as e:
        return False, f"Error deleting file record: {str(e)}"
    
    finally:
        conn.close()


# --- Audit logging ---
def log_audit(username, action, details):
    """Log an action to the audit log"""
    create_user_table()
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("""INSERT INTO audit_logs (username, action, details) 
                    VALUES (?, ?, ?)""",
                 (username, action, details))
        conn.commit()
    
    except Exception as e:
        print(f"Error logging audit: {e}")
    
    finally:
        conn.close()


def get_user_audit_logs(username, limit=100):
    """Get audit log for a specific user"""
    create_user_table()
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("""SELECT action, details, timestamp 
                    FROM audit_logs 
                    WHERE username = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?""", (username, limit))
        logs = c.fetchall()
        return logs if logs else []
    
    except Exception as e:
        print(f"Error retrieving audit log: {e}")
        return []
    
    finally:
        conn.close()


def get_all_audit_logs(limit=500):
    """Get all audit logs (admin function)"""
    create_user_table()
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("""SELECT username, action, details, timestamp 
                    FROM audit_log 
                    ORDER BY timestamp DESC 
                    LIMIT ?""", (limit,))
        logs = c.fetchall()
        return logs if logs else []
    
    except Exception as e:
        print(f"Error retrieving audit logs: {e}")
        return []
    
    finally:
        conn.close()


# --- User management ---
def change_password(username, old_password, new_password):
    """Change user password"""
    # First verify old password
    ok, msg = login_user(username, old_password)
    if not ok:
        return False, "Old password is incorrect"
    
    # Validate new password
    strength_ok, strength_msg = verify_password_strength(new_password)
    if not strength_ok:
        return False, strength_msg
    
    # Generate new hash and salt
    salt = generate_salt()
    password_hash = hash_password(new_password, salt)
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("UPDATE users SET password_hash = ?, salt = ? WHERE username = ?",
                 (password_hash, salt, username))
        conn.commit()
        
        log_audit(username, "PASSWORD_CHANGED", "User password changed successfully")
        return True, "Password changed successfully"
    
    except Exception as e:
        return False, f"Error changing password: {str(e)}"
    
    finally:
        conn.close()


def deactivate_user(username):
    """Deactivate a user account"""
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("UPDATE users SET is_active = 0 WHERE username = ?", (username,))
        conn.commit()
        
        log_audit(username, "ACCOUNT_DEACTIVATED", "User account deactivated")
        return True, "User account deactivated"
    
    except Exception as e:
        return False, f"Error deactivating user: {str(e)}"
    
    finally:
        conn.close()


def reactivate_user(username):
    """Reactivate a user account"""
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    
    try:
        c.execute("UPDATE users SET is_active = 1 WHERE username = ?", (username,))
        conn.commit()
        
        log_audit(username, "ACCOUNT_REACTIVATED", "User account reactivated")
        return True, "User account reactivated"
    
    except Exception as e:
        return False, f"Error reactivating user: {str(e)}"
    
    finally:
        conn.close()


def get_all_users():
    """Get list of all users (admin function)"""
    create_user_table()
    
    conn = sqlite3.connect("database/sfs.db")
    c = conn.cursor()
    c.execute("SELECT username, created_at, last_login, is_active FROM users ORDER BY created_at DESC")
    users = c.fetchall()
    conn.close()
    
    return users if users else []


def get_user_statistics(username):
    """Get statistics for a user"""
    try:
        files = get_user_files(username)
        file_count = len(files) if files else 0
        
        user_info = get_user_info(username)
        
        return {
            "username": username,
            "file_count": file_count,
            "created_at": user_info["created_at"] if user_info else None,
            "last_login": user_info["last_login"] if user_info else None,
            "is_active": user_info["is_active"] if user_info else False
        }
    
    except Exception as e:
        return {"error": str(e)}