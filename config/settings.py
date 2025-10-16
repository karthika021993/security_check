# config/settings.py

import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
DB_CONFIG = {
    'sqlite': {
        'drivername': 'sqlite',
        'database': 'securecheck.db'  # Local SQLite database file
    },
    'postgresql': {
        'drivername': 'postgresql',
        'username': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'admin123'),
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '5432'),
        'database': os.getenv('DB_NAME', 'securecheck_db')
    },
    'mysql': {
        'drivername': 'mysql+mysqlconnector',
        'username': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '3306'),
        'database': os.getenv('DB_NAME', 'securecheck_db')
    }
}

# App Configuration
APP_CONFIG = {
    'app_name': 'SecureCheck',
    'version': '1.0.0',
    'debug': os.getenv('DEBUG', 'True').lower() == 'true',
    'secret_key': os.getenv('SECRET_KEY', 'your-secret-key-here'),
    'db_type': os.getenv('DB_TYPE', 'sqlite')  # Use SQLite by default
}

# Security Configuration
SECURITY_CONFIG = {
    'session_duration': 3600,
    'password_min_length': 8,
    'allowed_roles': ['officer', 'supervisor', 'admin']
}