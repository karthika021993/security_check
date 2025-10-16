# utils/helpers.py

import pandas as pd
import streamlit as st
from datetime import datetime, timedelta

def format_duration(minutes):
    """Format duration in minutes to a readable string."""
    if minutes < 60:
        return f"{minutes} min"
    else:
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours}h {mins}min"

def format_large_number(num):
    """Format large numbers with commas."""
    return f"{num:,}"

def get_date_range():
    """Get a date range for filtering."""
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    return start_date, end_date

def validate_file_upload(uploaded_file):
    """Validate an uploaded file."""
    if uploaded_file is not None:
        if uploaded_file.type in ["application/vnd.ms-excel", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"]:
            return True
        else:
            st.error("Please upload an Excel file (.xlsx)")
            return False
    return False

@st.cache_data
def convert_df_to_csv(df):
    """Convert DataFrame to CSV for downloading."""
    return df.to_csv(index=False).encode('utf-8')

def display_metrics(metrics_dict, columns=4):
    """Display metrics in a grid."""
    cols = st.columns(columns)
    for i, (key, value) in enumerate(metrics_dict.items()):
        cols[i % columns].metric(key, value)