# utils/helpers.py

import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import base64

def format_duration(minutes):
    """Format duration in minutes to readable string"""
    if minutes < 60:
        return f"{minutes} min"
    else:
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours}h {mins}min"

def format_large_number(num):
    """Format large numbers with commas"""
    return f"{num:,}"

def validate_date_range(start_date, end_date):
    """Validate that start date is before end date"""
    if start_date and end_date:
        if start_date > end_date:
            return False, "Start date must be before end date"
    return True, ""

def get_date_filters():
    """Get common date filter options"""
    today = datetime.now().date()
    return {
        "Today": (today, today),
        "Last 7 days": (today - timedelta(days=7), today),
        "Last 30 days": (today - timedelta(days=30), today),
        "Last 90 days": (today - timedelta(days=90), today),
        "This year": (datetime(today.year, 1, 1).date(), today)
    }

def create_download_link(df, filename="data.csv", text="Download CSV"):
    """Create a download link for DataFrame"""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">{text}</a>'
    return href

def display_metrics_grid(metrics_dict, columns=4):
    """Display metrics in a grid layout"""
    cols = st.columns(columns)
    for i, (key, value) in enumerate(metrics_dict.items()):
        cols[i % columns].metric(key, value)

def safe_execute_query(db_handler, query, params=None, default=pd.DataFrame()):
    """Safely execute query with error handling"""
    try:
        result = db_handler.execute_query(query, params)
        return result if result is not None else default
    except Exception as e:
        st.error(f"Query execution error: {e}")
        return default

def log_activity(db_handler, user_id, activity_type, description):
    """Log user activity"""
    query = """
        INSERT INTO activity_log (user_id, activity_type, description, timestamp)
        VALUES (%s, %s, %s, NOW())
    """
    return db_handler.execute_query(query, (user_id, activity_type, description))