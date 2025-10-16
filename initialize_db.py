
# initialize_db.py

from src.database_handler import DatabaseHandler
from config.settings import APP_CONFIG

def initialize_database():
    """Initialize database with tables"""
    print("🚀 Initializing SecureCheck Database...")
    
    try:
        # Connect to database
        db_type = APP_CONFIG.get('db_type', 'sqlite')
        db = DatabaseHandler(db_type)
        
        print(f"📊 Creating tables in {db_type}...")
        
        # Create traffic_stops_log table
        create_traffic_stops = """
        CREATE TABLE IF NOT EXISTS traffic_stops_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stop_date DATE NOT NULL,
            stop_time TIME NOT NULL,
            country_name VARCHAR(100),
            driver_gender VARCHAR(10),
            driver_age_raw INTEGER,
            driver_age INTEGER,
            driver_race VARCHAR(50),
            violation_raw TEXT,
            violation VARCHAR(100),
            search_conducted BOOLEAN DEFAULT 0,
            search_type VARCHAR(100),
            stop_outcome VARCHAR(50),
            is_arrested BOOLEAN DEFAULT 0,
            stop_duration VARCHAR(50),
            drugs_related_stop BOOLEAN DEFAULT 0,
            officer_id VARCHAR(50),
            check_post_id VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        db.execute_query(create_traffic_stops)
        print("✅ traffic_stops_log table created")
        
        # Create system_users table
        create_users = """
        CREATE TABLE IF NOT EXISTS system_users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            user_role VARCHAR(20) DEFAULT 'officer',
            full_name VARCHAR(100),
            check_post_id VARCHAR(50),
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        db.execute_query(create_users)
        print("✅ system_users table created")
        
        # Create indexes
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_stop_date ON traffic_stops_log(stop_date)",
            "CREATE INDEX IF NOT EXISTS idx_violation ON traffic_stops_log(violation)",
            "CREATE INDEX IF NOT EXISTS idx_driver_age ON traffic_stops_log(driver_age)",
            "CREATE INDEX IF NOT EXISTS idx_country_name ON traffic_stops_log(country_name)",
            "CREATE INDEX IF NOT EXISTS idx_is_arrested ON traffic_stops_log(is_arrested)",
            "CREATE INDEX IF NOT EXISTS idx_drugs_related ON traffic_stops_log(drugs_related_stop)"
        ]
        
        for idx_query in indexes:
            db.execute_query(idx_query)
        
        print("✅ Indexes created")
        
        # Initialize admin user
        from src.auth_manager import AuthManager
        auth = AuthManager(db)
        
        # Check if admin exists
        check_admin = db.execute_query("SELECT COUNT(*) as count FROM system_users WHERE username = 'admin'")
        
        if check_admin is not None and check_admin.iloc[0]['count'] == 0:
            auth.create_user('admin', 'admin123', 'admin', 'System Administrator', 'karthika')
            print("✅ Admin user created")
            print("   👤 Username: admin")
            print("   🔑 Password: admin123")
        else:
            print("✅ Admin user already exists")
        
        print("\n" + "="*60)
        print("✅ Database initialization complete!")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    initialize_database()