# src/auth_manager.py

import streamlit as st
import hashlib
import secrets
from datetime import datetime, timedelta
from functools import wraps

class AuthManager:
    def __init__(self, db_handler):
        self.db_handler = db_handler
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_user(self, username, password):
        """Verify user credentials"""
        query = """
            SELECT * FROM system_users 
            WHERE username = :username AND password_hash = :password_hash AND is_active = 1
        """
        hashed_password = self.hash_password(password)
        result = self.db_handler.execute_query(query, {'username': username, 'password_hash': hashed_password})
        return not result.empty if result is not None else False
    
    def authenticate_user(self, username, password):
        """Authenticate user and return user info"""
        query = """
            SELECT user_id, username, user_role, full_name, check_post_id 
            FROM system_users 
            WHERE username = :username AND password_hash = :password_hash AND is_active = 1
        """
        hashed_password = self.hash_password(password)
        result = self.db_handler.execute_query(query, {'username': username, 'password_hash': hashed_password})
        
        if result is not None and not result.empty:
            user_data = result.iloc[0].to_dict()
            return user_data
        return None
    
    def create_user(self, username, password, role='officer', full_name=None, check_post_id=None):
        """Create new user"""
        query = """
            INSERT INTO system_users (username, password_hash, user_role, full_name, check_post_id)
            VALUES (:username, :password_hash, :role, :full_name, :check_post_id)
        """
        hashed_password = self.hash_password(password)
        params = {
            'username': username,
            'password_hash': hashed_password,
            'role': role,
            'full_name': full_name,
            'check_post_id': check_post_id
        }
        return self.db_handler.execute_query(query, params)
    
    def init_admin_user(self):
        """Initialize admin user if not exists"""
        check_query = "SELECT COUNT(*) as count FROM system_users WHERE username = 'admin'"
        result = self.db_handler.execute_query(check_query)
        
        if result is not None and result.iloc[0]['count'] == 0:
            self.create_user('admin', 'admin123', 'admin', 'System Administrator', 'HQ001')
            print("✅ Admin user created: admin/admin123")
    
    def check_authorization(self, required_role):
        """Check if the current user has the required role"""
        if 'user' not in st.session_state or st.session_state.user is None:
            return False
        
        user_role = st.session_state.user.get('user_role', st.session_state.user.get('role', 'officer'))
        
        role_hierarchy = {
            'admin': 3,
            'supervisor': 2,
            'officer': 1
        }
        
        return role_hierarchy.get(user_role, 0) >= role_hierarchy.get(required_role, 0)

# Decorators
def login_required(func):
    """Decorator to require login for specific pages"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user' not in st.session_state or not st.session_state.user:
            st.error("⚠️ Please log in to access this page")
            st.stop()
        return func(*args, **kwargs)
    return wrapper

def admin_required(func):
    """Decorator to require admin privileges"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user' not in st.session_state or st.session_state.user is None:
            st.error("⚠️ Please log in to access this page")
            st.stop()
        
        user_role = st.session_state.user.get('user_role', st.session_state.user.get('role', 'officer'))
        
        if user_role != 'admin':
            st.error("⚠️ Admin privileges required to access this page")
            st.stop()
        
        return func(*args, **kwargs)
    return wrapper