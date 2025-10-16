# dashboard/logs.py

import streamlit as st
import pandas as pd
from datetime import datetime, date, time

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

def show_logs(analytics_engine):
    """Enhanced logs viewing and management page with filters and add functionality"""
    st.header("📋 Traffic Stops Logs Management")
    
    # Create tabs for different views
    tab1, tab2 = st.tabs(["📊 View Logs", "➕ Add New Log"])
    
    with tab1:
        show_logs_view(analytics_engine)
    
    with tab2:
        show_add_log_form(analytics_engine)

def show_add_log_form(analytics_engine):
    """Form to add new traffic stop log"""
    st.subheader("➕ Add New Traffic Stop Log")
    
    with st.form("add_log_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Stop Information**")
            stop_date = st.date_input("Stop Date", value=date.today())
            stop_time = st.time_input("Stop Time", value=time(12, 0))
            country_name = st.selectbox("Country", ["USA", "Canada", "UK", "Australia", "Other"])
            
            st.write("**Driver Information**")
            driver_gender = st.selectbox("Driver Gender", ["M", "F", "Other"])
            driver_age = st.number_input("Driver Age", min_value=16, max_value=100, value=30)
            driver_race = st.selectbox("Driver Race", ["White", "Black", "Hispanic", "Asian", "Other"])
        
        with col2:
            st.write("**Violation Details**")
            violation = st.selectbox("Violation Type", [
                "Speeding",
                "Seat belt",
                "Red light",
                "DUI",
                "Equipment",
                "Stop sign",
                "Cell phone",
                "Other"
            ])
            
            st.write("**Stop Outcome**")
            search_conducted = st.checkbox("Search Conducted")
            search_type = st.selectbox("Search Type", ["None", "Consent", "Probable Cause", "Warrant", "Incident to Arrest"])
            stop_outcome = st.selectbox("Stop Outcome", ["Warning", "Citation", "Arrest", "No Action"])
            is_arrested = st.checkbox("Driver Arrested")
            stop_duration = st.selectbox("Stop Duration", ["0-15 Min", "16-30 Min", "30+ Min"])
            drugs_related_stop = st.checkbox("Drug-Related Stop")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            officer_id = st.text_input("Officer ID (Optional)", value="")
        with col2:
            check_post_id = st.text_input("Check Post ID (Optional)", value="")
        
        submitted = st.form_submit_button("💾 Submit Log", type="primary", use_container_width=True)
        
        if submitted:
            try:
                # Prepare data
                new_log = {
                    'stop_date': stop_date,
                    'stop_time': stop_time.strftime('%H:%M'),
                    'country_name': country_name,
                    'driver_gender': driver_gender,
                    'driver_age_raw': driver_age,
                    'driver_age': driver_age,
                    'driver_race': driver_race,
                    'violation_raw': violation,
                    'violation': violation,
                    'search_conducted': 1 if search_conducted else 0,
                    'search_type': search_type if search_conducted else None,
                    'stop_outcome': stop_outcome,
                    'is_arrested': 1 if is_arrested else 0,
                    'stop_duration': stop_duration,
                    'drugs_related_stop': 1 if drugs_related_stop else 0,
                    'officer_id': officer_id if officer_id else None,
                    'check_post_id': check_post_id if check_post_id else None
                }
                
                # Insert into database
                columns = ', '.join(new_log.keys())
                placeholders = ', '.join([':' + key for key in new_log.keys()])
                query = f"INSERT INTO traffic_stops_log ({columns}) VALUES ({placeholders})"
                
                result = analytics_engine.db_handler.execute_query(query, new_log)
                
                if result:
                    st.success("✅ Traffic stop log added successfully!")
                    st.balloons()
                else:
                    st.error("❌ Failed to add log")
            except Exception as e:
                st.error(f"❌ Error adding log: {e}")

def show_logs_view(analytics_engine):
    """View logs with advanced filtering"""
    st.subheader("🔍 Filter Traffic Stops")
    
    # Advanced filters in expandable section
    with st.expander("🎛️ Advanced Filters", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Country filter
            countries = analytics_engine.db_handler.execute_query(
                "SELECT DISTINCT country_name FROM traffic_stops_log WHERE country_name IS NOT NULL ORDER BY country_name"
            )
            country_options = ['All'] + (countries['country_name'].tolist() if not countries.empty else [])
            selected_country = st.selectbox("Country", country_options)
        
        with col2:
            # Gender filter
            genders = analytics_engine.db_handler.execute_query(
                "SELECT DISTINCT driver_gender FROM traffic_stops_log WHERE driver_gender IS NOT NULL ORDER BY driver_gender"
            )
            gender_options = ['All'] + (genders['driver_gender'].tolist() if not genders.empty else [])
            selected_gender = st.selectbox("Gender", gender_options)
        
        with col3:
            # Violation filter
            violations = analytics_engine.db_handler.execute_query(
                "SELECT DISTINCT violation FROM traffic_stops_log WHERE violation IS NOT NULL ORDER BY violation"
            )
            violation_options = ['All'] + (violations['violation'].tolist() if not violations.empty else [])
            selected_violation = st.selectbox("Violation", violation_options)
        
        with col4:
            # Race filter
            races = analytics_engine.db_handler.execute_query(
                "SELECT DISTINCT driver_race FROM traffic_stops_log WHERE driver_race IS NOT NULL ORDER BY driver_race"
            )
            race_options = ['All'] + (races['driver_race'].tolist() if not races.empty else [])
            selected_race = st.selectbox("Race", race_options)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Outcome filter
            outcomes = analytics_engine.db_handler.execute_query(
                "SELECT DISTINCT stop_outcome FROM traffic_stops_log WHERE stop_outcome IS NOT NULL ORDER BY stop_outcome"
            )
            outcome_options = ['All'] + (outcomes['stop_outcome'].tolist() if not outcomes.empty else [])
            selected_outcome = st.selectbox("Outcome", outcome_options)
        
        with col2:
            # Arrest filter
            arrest_filter = st.selectbox("Arrest Status", ['All', 'Arrested', 'Not Arrested'])
        
        with col3:
            # Search filter
            search_filter = st.selectbox("Search Conducted", ['All', 'Yes', 'No'])
        
        with col4:
            # Drug filter
            drug_filter = st.selectbox("Drug Related", ['All', 'Yes', 'No'])
        
        # Date range filter
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", value=None)
        with col2:
            end_date = st.date_input("End Date", value=None)
        
        # Age range filter
        col1, col2 = st.columns(2)
        with col1:
            min_age = st.number_input("Min Age", min_value=0, max_value=100, value=0)
        with col2:
            max_age = st.number_input("Max Age", min_value=0, max_value=100, value=100)
    
    # Build dynamic query
    query = "SELECT * FROM traffic_stops_log WHERE 1=1"
    params = {}
    
    if selected_country != 'All':
        query += " AND country_name = :country"
        params['country'] = selected_country
    
    if selected_gender != 'All':
        query += " AND driver_gender = :gender"
        params['gender'] = selected_gender
    
    if selected_violation != 'All':
        query += " AND violation = :violation"
        params['violation'] = selected_violation
    
    if selected_race != 'All':
        query += " AND driver_race = :race"
        params['race'] = selected_race
    
    if selected_outcome != 'All':
        query += " AND stop_outcome = :outcome"
        params['outcome'] = selected_outcome
    
    if arrest_filter == 'Arrested':
        query += " AND is_arrested = 1"
    elif arrest_filter == 'Not Arrested':
        query += " AND is_arrested = 0"
    
    if search_filter == 'Yes':
        query += " AND search_conducted = 1"
    elif search_filter == 'No':
        query += " AND search_conducted = 0"
    
    if drug_filter == 'Yes':
        query += " AND drugs_related_stop = 1"
    elif drug_filter == 'No':
        query += " AND drugs_related_stop = 0"
    
    if start_date:
        query += " AND stop_date >= :start_date"
        params['start_date'] = start_date
    
    if end_date:
        query += " AND stop_date <= :end_date"
        params['end_date'] = end_date
    
    if min_age > 0 or max_age < 100:
        query += " AND driver_age BETWEEN :min_age AND :max_age"
        params['min_age'] = min_age
        params['max_age'] = max_age
    
    query += " ORDER BY stop_date DESC, stop_time DESC"
    
    # Execute and display
    with st.spinner("Loading data..."):
        filtered_data = analytics_engine.db_handler.execute_query(query, params)
        
        if filtered_data is not None and not filtered_data.empty:
            # Display summary metrics
            st.subheader(f"📊 Results Summary ({len(filtered_data)} records)")
            
            col1, col2, col3, col4 = st.columns(4)
            
            arrest_count = filtered_data['is_arrested'].sum()
            search_count = filtered_data['search_conducted'].sum()
            drug_count = filtered_data['drugs_related_stop'].sum()
            
            col1.metric("Total Stops", len(filtered_data))
            col2.metric("Arrests", arrest_count)
            col3.metric("Searches", search_count)
            col4.metric("Drug-Related", drug_count)
            
            # Pagination controls
            st.subheader("📄 All Data (Paginated)")
            
            # Records per page selector
            records_per_page = st.selectbox("Records per page", [20, 50, 100, 500, "All"], index=0)
            
            if records_per_page == "All":
                display_data = filtered_data
                st.info(f"Showing all {len(filtered_data)} records")
            else:
                # Calculate pagination
                total_records = len(filtered_data)
                total_pages = (total_records + records_per_page - 1) // records_per_page
                
                # Page selector
                page = st.number_input(
                    f"Page (1-{total_pages})", 
                    min_value=1, 
                    max_value=total_pages, 
                    value=1,
                    step=1
                )
                
                # Calculate slice
                start_idx = (page - 1) * records_per_page
                end_idx = min(start_idx + records_per_page, total_records)
                display_data = filtered_data.iloc[start_idx:end_idx]
                
                st.info(f"Showing records {start_idx + 1} to {end_idx} of {total_records}")
            
            # Display data with formatting
            st.dataframe(
                display_data,
                use_container_width=True,
                height=500
            )
            
            # Download options
            col1, col2 = st.columns(2)
            
            with col1:
                csv = filtered_data.to_csv(index=False)
                st.download_button(
                    label="📥 Download as CSV",
                    data=csv,
                    file_name=f"traffic_stops_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            with col2:
                # Download as Excel
                try:
                    from io import BytesIO
                    buffer = BytesIO()
                    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                        filtered_data.to_excel(writer, index=False, sheet_name='Traffic Stops')
                    buffer.seek(0)
                    
                    st.download_button(
                        label="📥 Download as Excel",
                        data=buffer,
                        file_name=f"traffic_stops_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                except:
                    st.info("Excel download requires openpyxl")
        else:
            st.warning("⚠️ No data found for the selected filters")
            st.info("Try adjusting your filter criteria")