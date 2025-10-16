# src/database_handler.py

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from config.settings import DB_CONFIG, APP_CONFIG
import os

class DatabaseHandler:
    def __init__(self, db_type=None):
        # Use db_type from APP_CONFIG if not specified
        if db_type is None:
            db_type = APP_CONFIG.get('db_type', 'sqlite')
        
        self.db_type = db_type
        self.db_config = DB_CONFIG.get(db_type)
        
        if not self.db_config:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        self.engine = self._create_engine()
        self.test_connection()
    
    def _create_engine(self):
        """Create SQLAlchemy engine"""
        if self.db_type == 'sqlite':
            # SQLite connection string
            db_path = self.db_config.get('database', 'securecheck.db')
            connection_string = f"sqlite:///{db_path}"
            print(f"📁 Using SQLite database: {db_path}")
        else:
            # PostgreSQL/MySQL connection string
            connection_string = (
                f"{self.db_config['drivername']}://"
                f"{self.db_config['username']}:{self.db_config['password']}@"
                f"{self.db_config['host']}:{self.db_config['port']}/"
                f"{self.db_config['database']}"
            )
            print(f"🔗 Connecting to {self.db_type}...")
        
        return create_engine(connection_string, pool_pre_ping=True)
    
    def test_connection(self):
        """Test database connection"""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                print(f"✅ Database connection successful ({self.db_type})")
        except SQLAlchemyError as e:
            print(f"❌ Database connection failed: {e}")
            raise
    
    def execute_query(self, query, params=None):
        """Execute SQL query and return results - ALWAYS returns DataFrame or None"""
        try:
            with self.engine.connect() as conn:
                if params:
                    result = conn.execute(text(query), params)
                else:
                    result = conn.execute(text(query))
                
                if result.returns_rows:
                    # Convert to DataFrame
                    df = pd.DataFrame(result.fetchall(), columns=result.keys())
                    return df
                else:
                    # For INSERT/UPDATE/DELETE queries
                    conn.commit()
                    return pd.DataFrame()  # Return empty DataFrame instead of True
            
        except SQLAlchemyError as e:
            print(f"⚠️ Query execution failed: {e}")
            # Return empty DataFrame instead of None
            return pd.DataFrame()
        except Exception as e:
            print(f"⚠️ Unexpected error: {e}")
            return pd.DataFrame()
    
    def insert_dataframe(self, df, table_name, if_exists='replace'):
        """Insert DataFrame into database table"""
        try:
            df.to_sql(
                table_name, 
                self.engine, 
                if_exists=if_exists, 
                index=False
            )
            print(f"✅ Data inserted into {table_name} successfully ({len(df)} rows)")
            return True
        except Exception as e:
            print(f"❌ Data insertion failed: {e}")
            return False
    
    def get_table_names(self):
        """Get list of all tables in database"""
        try:
            if self.db_type == 'sqlite':
                query = "SELECT name FROM sqlite_master WHERE type='table'"
            else:
                query = "SELECT table_name FROM information_schema.tables WHERE table_schema='public'"
            
            result = self.execute_query(query)
            
            if result is not None and not result.empty:
                return result.iloc[:, 0].tolist()
            else:
                return []
        except Exception as e:
            print(f"⚠️ Error getting table names: {e}")
            return []