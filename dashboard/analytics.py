# dashboard/analytics.py

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from database.queries import QUERIES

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

def show_analytics(analytics_engine):
    st.header("Advanced Analytics")
    
    # Query selection
    query_options = {
        "Top Drug-Related Vehicles": "top_drug_vehicles",
        "Age Group Arrest Rates": "age_group_arrest_rate", 
        "Peak Stop Hours": "peak_stop_hours",
        "Yearly Breakdown by Country": "yearly_breakdown_by_country",
        "Violation Arrest Rates": "violations_associated_arrests",
        "Common Violations Under 25": "common_violations_under_25",
        "Countries with Highest Drug Stops": "countries_highest_drug_stops",
        "Temporal Analysis of Stops": "temporal_analysis_stops"
    }
    
    selected_query = st.selectbox("Select Analysis", list(query_options.keys()))
    
    if st.button("Run Analysis"):
        with st.spinner("Running analysis..."):
            result = analytics_engine.execute_sql_query(query_options[selected_query])
            
            if not result.empty:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Data Results")
                    st.dataframe(result, use_container_width=True)
                
                with col2:
                    st.subheader("Visualization")
                    if len(result.columns) >= 2:
                        # Determine the best chart type based on data
                        if selected_query in ["Peak Stop Hours", "Age Group Arrest Rates"]:
                            fig = px.bar(result, x=result.columns[0], y=result.columns[1])
                        elif selected_query in ["Violation Arrest Rates", "Common Violations Under 25"]:
                            fig = px.pie(result, names=result.columns[0], values=result.columns[1])
                        else:
                            fig = px.line(result, x=result.columns[0], y=result.columns[1])
                        
                        st.plotly_chart(fig, use_container_width=True)
    
    # Custom query execution
    st.subheader("Custom Query")
    custom_query = st.text_area("Enter your SQL query (SELECT statements only):")
    
    if st.button("Execute Custom Query"):
        if custom_query:
            if custom_query.strip().upper().startswith('SELECT'):
                result = analytics_engine.db_handler.execute_query(custom_query)
                if result is not None:
                    st.dataframe(result, use_container_width=True)
                else:
                    st.error("Query execution failed.")
            else:
                st.error("Only SELECT queries are allowed for security reasons.")