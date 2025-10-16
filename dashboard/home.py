# dashboard/home.py

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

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

def show_home(analytics_engine):
    """Home dashboard with overview metrics"""
    st.markdown('<div class="main-header">🏠 SecureCheck Dashboard</div>', unsafe_allow_html=True)
    
    # System metrics
    try:
        metrics = analytics_engine.get_system_metrics()
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Records", f"{metrics.get('total_records', 0):,}")
        with col2:
            st.metric("Arrest Rate", f"{metrics.get('arrest_rate', 0)}%")
        with col3:
            st.metric("Search Rate", f"{metrics.get('search_rate', 0)}%")
        with col4:
            st.metric("Active Check Posts", "12")
    except Exception as e:
        st.error(f"Could not load metrics: {e}")
    
    st.markdown("---")
    
    # Recent activity and alerts
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📊 Recent Traffic Stops")
        try:
            recent_data = analytics_engine.db_handler.execute_query("""
                SELECT stop_date, stop_time, driver_gender, driver_age, violation, is_arrested, stop_outcome
                FROM traffic_stops_log 
                ORDER BY stop_date DESC, stop_time DESC 
                LIMIT 10
            """)
            
            if recent_data is not None and not recent_data.empty:
                st.dataframe(recent_data, use_container_width=True, height=350)
            else:
                st.info("📭 No recent data available")
        except Exception as e:
            st.warning(f"Could not load recent data: {e}")
    
    with col2:
        st.subheader("🚨 Quick Alerts")
        
        try:
            # High arrest rate violations
            alerts = analytics_engine.execute_sql_query('violations_associated_arrests')
            
            if alerts is not None and not alerts.empty and len(alerts) > 0:
                top_alert = alerts.iloc[0]
                st.warning(f"⚠️ **{top_alert['violation']}**\n\n{top_alert['arrest_rate']}% arrest rate")
            else:
                st.success("✅ No high-risk alerts")
            
            # Drug-related stops alert
            drug_stops = analytics_engine.db_handler.execute_query("""
                SELECT COUNT(*) as count FROM traffic_stops_log 
                WHERE drugs_related_stop = 1 AND stop_date = date('now')
            """)
            
            if drug_stops is not None and not drug_stops.empty and drug_stops.iloc[0]['count'] > 0:
                st.error(f"💊 {drug_stops.iloc[0]['count']} drug-related stops today")
            else:
                st.info("✅ No drug-related stops today")
        except Exception as e:
            st.info(f"Alerts unavailable")
    
    st.markdown("---")
    
    # Charts section
    st.subheader("📈 Operational Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Violation distribution
        try:
            violation_data = analytics_engine.execute_sql_query('violations_associated_arrests')
            
            if violation_data is not None and not violation_data.empty:
                fig = px.pie(
                    violation_data.head(6), 
                    names='violation', 
                    values='total_stops',
                    title="Top Violations Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("📊 No violation data available")
        except Exception as e:
            st.info("Violation chart unavailable")
    
    with col2:
        # Time distribution
        try:
            time_data = analytics_engine.execute_sql_query('peak_stop_hours')
            
            if time_data is not None and not time_data.empty:
                fig = px.bar(
                    time_data, 
                    x='hour_of_day', 
                    y='stop_count',
                    title="Stops by Hour of Day"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("📊 No time data available")
        except Exception as e:
            st.info("Time chart unavailable")
    
    st.markdown("---")
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📊 View Analytics", use_container_width=True):
            st.session_state.page = "Analytics"
            st.rerun()
    
    with col2:
        if st.button("📋 View All Logs", use_container_width=True):
            st.session_state.page = "Logs"
            st.rerun()
    
    with col3:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    
    with col4:
        total_records = analytics_engine.db_handler.execute_query(
            "SELECT COUNT(*) as count FROM traffic_stops_log"
        )
        if total_records is not None and not total_records.empty:
            count = total_records.iloc[0]['count']
            st.metric("Database Status", f"{count:,} records")
        else:
            st.metric("Database Status", "Unknown")