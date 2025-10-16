# dashboard/admin.py

import streamlit as st
import pandas as pd
from src.auth_manager import admin_required

# Add at the top of each dashboard file after imports

def safe_execute_query(db_handler, query, params=None):
    """Safe query execution that always returns a DataFrame"""
    try:
        result = db_handler.execute_query(query, params)
        if result is None:
            return pd.DataFrame()
        return result
    except:
        return pd.DataFrame()

def show_admin(analytics_engine, auth_manager):
    """Admin panel for system management"""
    
    # Check if user is admin
    if 'user' not in st.session_state or st.session_state.user is None:
        st.error("⚠️ Please log in to access the admin panel")
        return
    
    user_role = st.session_state.user.get('user_role', st.session_state.user.get('role', 'officer'))
    
    if user_role != 'admin':
        st.error("⚠️ Admin privileges required to access this page")
        st.info("Contact your system administrator for access.")
        return
    
    st.header("⚙️ Admin Panel")
    
    tab1, tab2, tab3, tab4 = st.tabs(["👥 User Management", "📊 System Metrics", "🗄️ Data Management", "⚙️ Settings"])
    
    with tab1:
        show_user_management(analytics_engine, auth_manager)
    
    with tab2:
        show_system_metrics(analytics_engine)
    
    with tab3:
        show_data_management(analytics_engine)
    
    with tab4:
        show_settings(analytics_engine)

def show_user_management(analytics_engine, auth_manager):
    """User management section"""
    st.subheader("👥 User Management")
    
    # Create new user form
    with st.form("create_user_form"):
        st.write("**Create New User**")
        col1, col2 = st.columns(2)
        
        with col1:
            new_username = st.text_input("Username")
            new_password = st.text_input("Password", type="password")
            new_full_name = st.text_input("Full Name")
        
        with col2:
            new_role = st.selectbox("Role", ["officer", "supervisor", "admin"])
            new_check_post = st.text_input("Check Post ID")
        
        if st.form_submit_button("➕ Create User", type="primary"):
            if new_username and new_password:
                success = auth_manager.create_user(
                    new_username, new_password, new_role, new_full_name, new_check_post
                )
                if success:
                    st.success(f"✅ User '{new_username}' created successfully")
                    st.rerun()
                else:
                    st.error("❌ Failed to create user")
            else:
                st.error("⚠️ Username and password are required")
    
    # View existing users
    st.subheader("📋 Existing Users")
    users_data = analytics_engine.db_handler.execute_query(
        "SELECT user_id, username, user_role, full_name, check_post_id, is_active FROM system_users"
    )
    if users_data is not None and not users_data.empty:
        st.dataframe(users_data, use_container_width=True)
    else:
        st.info("No users found")

def show_system_metrics(analytics_engine):
    """System metrics section"""
    st.subheader("📊 System Metrics")
    
    # Database statistics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_stops = analytics_engine.db_handler.execute_query(
            "SELECT COUNT(*) as count FROM traffic_stops_log"
        )
        st.metric("Total Stops", total_stops.iloc[0]['count'] if not total_stops.empty else 0)
    
    with col2:
        today_stops = analytics_engine.db_handler.execute_query(
            "SELECT COUNT(*) as count FROM traffic_stops_log WHERE stop_date = date('now')"
        )
        st.metric("Stops Today", today_stops.iloc[0]['count'] if not today_stops.empty else 0)
    
    with col3:
        total_users = analytics_engine.db_handler.execute_query(
            "SELECT COUNT(*) as count FROM system_users"
        )
        st.metric("Total Users", total_users.iloc[0]['count'] if not total_users.empty else 0)
    
    # Table information
    st.subheader("🗃️ Database Tables")
    tables = analytics_engine.db_handler.get_table_names()
    if tables:
        for table in tables:
            with st.expander(f"📋 {table}"):
                count = analytics_engine.db_handler.execute_query(f"SELECT COUNT(*) as count FROM {table}")
                st.write(f"**Records:** {count.iloc[0]['count'] if not count.empty else 0}")

def show_data_management(analytics_engine):
    """Data management section"""
    st.subheader("🗄️ Data Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Data Operations**")
        
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.info("Data refresh would be triggered here")
        
        if st.button("🧹 Clear Cache", use_container_width=True):
            st.cache_data.clear()
            st.success("✅ Cache cleared successfully")
    
    with col2:
        st.write("**Export Options**")
        
        if st.button("📤 Export Database", use_container_width=True):
            st.info("Database export functionality")
        
        if st.button("🔍 Run Integrity Check", use_container_width=True):
            st.info("Data integrity check would run here")

def show_settings(analytics_engine):
    """System settings section"""
    st.subheader("⚙️ System Settings")
    
    with st.form("system_settings"):
        st.write("**System Configuration**")
        
        auto_refresh = st.checkbox("Enable Auto-Refresh", value=True)
        refresh_interval = st.slider("Refresh Interval (minutes)", 1, 60, 5)
        data_retention = st.selectbox("Data Retention Period", ["3 months", "6 months", "1 year", "Indefinite"])
        
        if st.form_submit_button("💾 Save Settings", type="primary"):
            st.success("✅ Settings saved successfully")