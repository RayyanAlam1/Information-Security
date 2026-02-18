"""
Authentication Module
Handles password hashing and user verification
"""

from werkzeug.security import generate_password_hash, check_password_hash

def hash_password(password):
    """Hash password using werkzeug"""
    return generate_password_hash(password, method='pbkdf2:sha256')

def verify_password(hashed_password, password):
    """Verify password against hash"""
    return check_password_hash(hashed_password, password)

def authenticate_user(db, username, password):
    """Authenticate user and return user data if valid"""
    user = db.get_user_by_username(username)

    if user and verify_password(user['password'], password):
        return user
    return None
