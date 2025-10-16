
# main.py - Complete Updated Version

import streamlit as st
import pandas as pd
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

# Page configuration
st.set_page_config(
    page_title="SecureCheck",
    page_icon="🚓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Import with error handling
try:
    from src.database_handler import DatabaseHandler
    from src.etl_pipeline import ETLPipeline
    from src.analytics import AnalyticsEngine
    from src.auth_manager import AuthManager
    from config.settings import DB_CONFIG, APP_CONFIG
    import plotly.express as px
except ImportError as e:
    st.error(f"❌ Import Error: {e}")
    st.info("Please check that all required files are in place.")
    st.write(f"Current directory: {os.getcwd()}")
    st.stop()

class SecureCheckApp:
    def __init__(self):
        self.db_handler = None
        self.analytics = None
        self.auth_manager = None
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'db_connected' not in st.session_state:
            st.session_state.db_connected = False
        if 'data_loaded' not in st.session_state:
            st.session_state.data_loaded = False
        if 'user' not in st.session_state:
            st.session_state.user = None
        if 'page' not in st.session_state:
            st.session_state.page = "Home"
        if 'db_handler' not in st.session_state:
            st.session_state.db_handler = None
        if 'auth_manager' not in st.session_state:
            st.session_state.auth_manager = None
        if 'analytics' not in st.session_state:
            st.session_state.analytics = None
    
    def connect_database(self):
        """Connect to database"""
        try:
            # Auto-detect database type from config
            db_type = APP_CONFIG.get('db_type', 'sqlite')
            st.info(f"🔌 Connecting to {db_type.upper()} database...")
            
            self.db_handler = DatabaseHandler(db_type)
            self.analytics = AnalyticsEngine(self.db_handler)
            self.auth_manager = AuthManager(self.db_handler)
            
            # Store in session state
            st.session_state.db_handler = self.db_handler
            st.session_state.auth_manager = self.auth_manager
            st.session_state.analytics = self.analytics
            st.session_state.db_connected = True
            
            st.success(f"✅ {db_type.upper()} database connected successfully!")
            return True
        except Exception as e:
            st.error(f"❌ Database connection failed: {e}")
            st.info("💡 Tip: Run 'python initialize_db.py' first to set up the database")
            return False
    
    def run_etl_pipeline(self):
        """Run ETL pipeline - supports both CSV and Excel"""
        # Try CSV first, then Excel
        csv_file = "data/traffic_stops.csv"
        excel_file = "data/traffic_stops.xlsx"
        
        data_file = None
        if os.path.exists(csv_file):
            data_file = csv_file
            st.info(f"📄 Found CSV file: {csv_file}")
        elif os.path.exists(excel_file):
            data_file = excel_file
            st.info(f"📄 Found Excel file: {excel_file}")
        else:
            st.warning(f"⚠️ Data file not found")
            st.info("💡 Please place 'traffic_stops.csv' or 'traffic_stops.xlsx' in the 'data/' folder")
            
            # Offer to create sample data
            if st.button("🎲 Create Sample Data for Testing"):
                self.create_sample_data()
                return self.run_etl_pipeline()
            
            return False
        
        try:
            with st.spinner(f"📊 Loading data from {os.path.basename(data_file)}..."):
                etl = ETLPipeline(data_file)
                success = etl.run_pipeline(self.db_handler)
                
                if success:
                    st.session_state.data_loaded = True
                    st.success("✅ ETL pipeline completed successfully!")
                    
                    # Show data summary
                    count_result = self.db_handler.execute_query("SELECT COUNT(*) as count FROM traffic_stops_log")
                    if count_result is not None and not count_result.empty:
                        total_records = count_result.iloc[0]['count']
                        st.success(f"📊 Total records loaded: {total_records:,}")
                else:
                    st.error("❌ ETL pipeline failed")
                
                return success
        except Exception as e:
            st.error(f"❌ ETL pipeline error: {e}")
            import traceback
            st.code(traceback.format_exc())
            return False
    
    def create_sample_data(self):
        """Create sample data if file doesn't exist"""
        import numpy as np
        from datetime import datetime, timedelta
        import random
        
        os.makedirs('data', exist_ok=True)
        
        # Create sample data
        np.random.seed(42)
        n_records = 1000
        
        data = {
            'stop_date': [datetime.now().date() - timedelta(days=random.randint(0, 365)) for _ in range(n_records)],
            'stop_time': [f"{random.randint(0,23):02d}:{random.randint(0,59):02d}" for _ in range(n_records)],
            'country_name': random.choices(['USA', 'Canada', 'UK', 'Australia'], weights=[0.6, 0.2, 0.15, 0.05], k=n_records),
            'driver_gender': random.choices(['M', 'F'], weights=[0.7, 0.3], k=n_records),
            'driver_age': np.random.randint(18, 80, n_records),
            'driver_age_raw': np.random.randint(18, 80, n_records),
            'driver_race': random.choices(['White', 'Black', 'Hispanic', 'Asian'], weights=[0.6, 0.2, 0.15, 0.05], k=n_records),
            'violation': random.choices(['Speeding', 'Seat belt', 'Red light', 'DUI', 'Equipment'], k=n_records),
            'violation_raw': random.choices(['Speeding', 'Seat belt', 'Red light', 'DUI', 'Equipment'], k=n_records),
            'search_conducted': np.random.choice([True, False], p=[0.2, 0.8], size=n_records),
            'search_type': random.choices(['Consent', 'Probable Cause', 'Warrant', None], weights=[0.3, 0.3, 0.1, 0.3], k=n_records),
            'stop_outcome': random.choices(['Warning', 'Citation', 'Arrest'], weights=[0.5, 0.4, 0.1], k=n_records),
            'is_arrested': np.random.choice([True, False], p=[0.1, 0.9], size=n_records),
            'stop_duration': random.choices(['0-15 Min', '16-30 Min', '30+ Min'], weights=[0.7, 0.25, 0.05], k=n_records),
            'drugs_related_stop': np.random.choice([True, False], p=[0.05, 0.95], size=n_records)
        }
        
        df = pd.DataFrame(data)
        
        # Try to save as CSV (preferred) or Excel
        try:
            df.to_csv('data/traffic_stops.csv', index=False)
            st.success("✅ Sample data created: data/traffic_stops.csv")
        except:
            try:
                df.to_excel('data/traffic_stops.xlsx', index=False)
                st.success("✅ Sample data created: data/traffic_stops.xlsx")
            except:
                st.error("❌ Could not create sample data file")
    
    def show_login(self):
        """Show login form"""
        st.markdown('<div class="main-header">🚓 SecureCheck Login</div>', unsafe_allow_html=True)
        
        # Check if auth_manager is available
        if self.auth_manager is None:
            if st.session_state.get('auth_manager'):
                self.auth_manager = st.session_state.auth_manager
            else:
                st.error("⚠️ Authentication system not initialized")
                st.info("Please make sure the database is connected properly.")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🔄 Retry Connection", use_container_width=True):
                        st.session_state.db_connected = False
                        st.rerun()
                
                with col2:
                    if st.button("📚 Setup Instructions", use_container_width=True):
                        with st.expander("Setup Steps", expanded=True):
                            st.code("""
# 1. Initialize database
python initialize_db.py

# 2. Restart application
streamlit run main.py
                            """)
                return
        
        with st.form("login_form"):
            username = st.text_input("Username", value="admin", placeholder="Enter username")
            password = st.text_input("Password", type="password", value="admin123", placeholder="Enter password")
            submitted = st.form_submit_button("🔐 Login", use_container_width=True, type="primary")
            
            if submitted:
                try:
                    user = self.auth_manager.authenticate_user(username, password)
                    if user:
                        st.session_state.user = user
                        st.success(f"✅ Welcome, {user.get('full_name') or user.get('username')}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
                except Exception as e:
                    st.error(f"❌ Login error: {e}")
                    st.info("💡 Make sure you ran 'python initialize_db.py' to create the admin user")
        
        # Info box
        st.info("💡 **Default credentials:**\n- Username: `admin`\n- Password: `admin123`")
        
        with st.expander("⚙️ First Time Setup", expanded=False):
            st.markdown("""
            ### Setup Instructions
            
            1. **Initialize Database:**
```bash
            python initialize_db.py
```
            
            2. **Place Data File:**
            - Copy your `traffic_stops.csv` or `traffic_stops.xlsx` to the `data/` folder
            
            3. **Restart Application:**
```bash
            streamlit run main.py
```
            
            4. **Login:**
            - Use default credentials: admin / admin123
            """)
    
    def show_main_app(self):
        """Main application after login"""
        # Import dashboard modules
        try:
            from dashboard.home import show_home
            from dashboard.logs import show_logs
            from dashboard.analytics import show_analytics
            from dashboard.admin import show_admin
        except ImportError as e:
            st.error(f"❌ Dashboard import error: {e}")
            st.info("📊 Showing simplified interface...")
            self.show_simple_dashboard()
            return
        
        # Sidebar navigation
        with st.sidebar:
            st.title("🚓 SecureCheck")
            st.markdown("---")
            
            # User info
            st.markdown("### 👤 User Info")
            st.write(f"**Name:** {st.session_state.user.get('full_name') or st.session_state.user.get('username')}")
            st.write(f"**Role:** {st.session_state.user.get('role', 'officer').upper()}")
            st.markdown("---")
            
            # Navigation options
            st.markdown("### 📍 Navigation")
            pages = {
                "🏠 Home": "Home",
                "📋 Logs": "Logs",
                "📊 Analytics": "Analytics"
            }
            
            # Add Admin page for admin users
            if st.session_state.user.get('role') == 'admin':
                pages["⚙️ Admin"] = "Admin"
            
            selected_page = st.radio("Go to", list(pages.keys()), label_visibility="collapsed")
            selected_page_value = pages[selected_page]
            
            st.markdown("---")
            
            # System info
            st.markdown("### 📊 System Status")
            if st.session_state.data_loaded:
                st.success("✅ Data Loaded")
            else:
                st.warning("⚠️ No Data")
            
            st.markdown("---")
            
            # Logout button
            if st.button("🚪 Logout", use_container_width=True, type="primary"):
                st.session_state.user = None
                st.rerun()
        
        # Load db_handler and analytics from session state if not loaded
        if self.db_handler is None and st.session_state.get('db_handler'):
            self.db_handler = st.session_state.db_handler
            self.analytics = st.session_state.analytics
            self.auth_manager = st.session_state.auth_manager
        
        # Page routing
        try:
            if selected_page_value == "Home":
                show_home(self.analytics)
            elif selected_page_value == "Logs":
                show_logs(self.analytics)
            elif selected_page_value == "Analytics":
                show_analytics(self.analytics)
            elif selected_page_value == "Admin":
                show_admin(self.analytics, self.auth_manager)
        except Exception as e:
            st.error(f"❌ Page error: {e}")
            st.code(str(e))
            st.info("📊 Showing simplified dashboard instead...")
            self.show_simple_dashboard()
 #----------------------------------------------------------------------------------------------------------   
    def show_simple_dashboard(self):
      """Enhanced simplified dashboard with filters and all data"""
      st.header("📊 Traffic Stops Dashboard")
    
      # Metrics
      try:
          metrics = self.analytics.get_system_metrics()
          col1, col2, col3 = st.columns(3)
          col1.metric("Total Records", f"{metrics.get('total_records', 0):,}")
          col2.metric("Arrest Rate", f"{metrics.get('arrest_rate', 0)}%")
          col3.metric("Search Rate", f"{metrics.get('search_rate', 0)}%")
      except Exception as e:
          st.warning(f"Could not load metrics: {e}")
    
      st.markdown("---")
    
      # Filters
      st.subheader("🔍 Filters")
      with st.expander("Filter Options", expanded=False):
          col1, col2, col3, col4 = st.columns(4)
        
          with col1:
              countries = self.db_handler.execute_query(
                "SELECT DISTINCT country_name FROM traffic_stops_log WHERE country_name IS NOT NULL"
             )
              country_filter = st.selectbox("Country", ['All'] + (countries['country_name'].tolist() if not countries.empty else []))
        
          with col2:
              genders = self.db_handler.execute_query(
                "SELECT DISTINCT driver_gender FROM traffic_stops_log WHERE driver_gender IS NOT NULL"
              )
              gender_filter = st.selectbox("Gender", ['All'] + (genders['driver_gender'].tolist() if not genders.empty else []))
        
          with col3:
              violations = self.db_handler.execute_query(
                "SELECT DISTINCT violation FROM traffic_stops_log WHERE violation IS NOT NULL"
              )
              violation_filter = st.selectbox("Violation", ['All'] + (violations['violation'].tolist() if not violations.empty else []))
        
          with col4:
              outcomes = self.db_handler.execute_query(
                "SELECT DISTINCT stop_outcome FROM traffic_stops_log WHERE stop_outcome IS NOT NULL"
             )
              outcome_filter = st.selectbox("Outcome", ['All'] + (outcomes['stop_outcome'].tolist() if not outcomes.empty else []))
    
      # Build query
      query = "SELECT * FROM traffic_stops_log WHERE 1=1"
      params = {}
    
      if country_filter != 'All':
          query += " AND country_name = :country"
          params['country'] = country_filter
    
      if gender_filter != 'All':
          query += " AND driver_gender = :gender"
          params['gender'] = gender_filter
    
      if violation_filter != 'All':
          query += " AND violation = :violation"
          params['violation'] = violation_filter
    
      if outcome_filter != 'All':
          query += " AND stop_outcome = :outcome"
          params['outcome'] = outcome_filter
    
      query += " ORDER BY stop_date DESC, stop_time DESC"
    
      # Load data
      try:
          data = self.db_handler.execute_query(query, params)
        
          if data is not None and not data.empty:
              st.subheader(f"📋 All Data ({len(data):,} records)")
            
             # Pagination
              records_per_page = st.selectbox("Records per page", [50, 100, 500, 1000, "All"], index=0)
            
              if records_per_page == "All":
                  st.dataframe(data, use_container_width=True, height=600)
              else:
                  total_records = len(data)
                  total_pages = (total_records + records_per_page - 1) // records_per_page
                
                  page = st.number_input(f"Page (1-{total_pages})", min_value=1, max_value=total_pages, value=1)
                
                  start_idx = (page - 1) * records_per_page
                  end_idx = min(start_idx + records_per_page, total_records)
                
                  st.info(f"Showing records {start_idx + 1} to {end_idx} of {total_records:,}")
                  st.dataframe(data.iloc[start_idx:end_idx], use_container_width=True, height=600)
            
              # Download
              csv = data.to_csv(index=False)
              st.download_button(
                "📥 Download All Data (CSV)",
                data=csv,
                file_name="traffic_stops_all.csv",
                mime="text/csv"
              )
          else:
             st.info("No data available")
      except Exception as e:
         st.error(f"Error loading data: {e}")
    


    def run(self):
        """Main application runner"""
        # Check database connection
        if not st.session_state.db_connected:
            st.title("🚓 SecureCheck Setup")
            
            # Welcome message
            st.markdown("""
            ### Welcome to SecureCheck
            A real-time digital ledger for police check post management.
            """)
            
            st.info("🔧 Please connect to the database to continue")
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.subheader("📊 Database Configuration")
                st.code(f"""
Database Type: {APP_CONFIG.get('db_type', 'sqlite').upper()}
Database File: securecheck.db
Location: {os.path.abspath('securecheck.db')}
                """)
            
            with col2:
                st.subheader("🔍 Status Check")
                if os.path.exists('securecheck.db'):
                    st.success("✅ Database file exists")
                    
                    # Check if tables exist
                    try:
                        temp_db = DatabaseHandler(APP_CONFIG.get('db_type', 'sqlite'))
                        tables = temp_db.get_table_names()
                        if 'traffic_stops_log' in tables and 'system_users' in tables:
                            st.success("✅ Database tables initialized")
                        else:
                            st.warning("⚠️ Database tables missing")
                            st.info("Run: `python initialize_db.py`")
                    except:
                        st.warning("⚠️ Cannot verify database")
                else:
                    st.warning("⚠️ Database file not found")
                    st.info("💡 Click 'Connect to Database' to create it")
            
            st.markdown("---")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🔌 Connect to Database", type="primary", use_container_width=True):
                    if self.connect_database():
                        # Initialize admin user
                        try:
                            self.auth_manager.init_admin_user()
                            st.info("👤 Admin user initialized")
                        except:
                            pass
                        
                        # Try to run ETL after connection
                        with st.spinner("Loading data..."):
                            if self.run_etl_pipeline():
                                st.balloons()
                                st.rerun()
                            else:
                                st.warning("⚠️ No data loaded. You can add data later.")
                                st.rerun()
            
            with col2:
                if st.button("📚 Setup Guide", use_container_width=True):
                    with st.expander("Complete Setup Guide", expanded=True):
                        st.markdown("""
                        ### Step-by-Step Setup
                        
                        **1. Initialize Database:**
```bash
                        python initialize_db.py
```
                        
                        **2. Add Your Data:**
                        - Place `traffic_stops.csv` or `traffic_stops.xlsx` in the `data/` folder
                        
                        **3. Connect:**
                        - Click "Connect to Database" button above
                        
                        **4. Login:**
                        - Username: `admin`
                        - Password: `admin123`
                        """)
            
            with col3:
                if st.button("🎲 Create Sample Data", use_container_width=True):
                    with st.spinner("Creating sample data..."):
                        self.create_sample_data()
                        st.success("✅ Sample data created!")
            
            return
        
        # Load db_handler from session state if not loaded
        if self.db_handler is None and st.session_state.get('db_handler'):
            self.db_handler = st.session_state.db_handler
            self.analytics = st.session_state.analytics
            self.auth_manager = st.session_state.auth_manager
        
        # Check authentication
        if st.session_state.user is None:
            self.show_login()
        else:
            self.show_main_app()

def main():
    app = SecureCheckApp()
    app.run()

if __name__ == "__main__":
    main()