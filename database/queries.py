# database/queries.py

# Predefined SQL queries for SecureCheck (SQLite compatible)

QUERIES = {
    # Vehicle-Based Queries
    "top_drug_vehicles": """
        SELECT driver_race, COUNT(*) as stop_count 
        FROM traffic_stops_log 
        WHERE drugs_related_stop = 1
        GROUP BY driver_race 
        ORDER BY stop_count DESC 
        LIMIT 10
    """,
    
    "frequently_searched_vehicles": """
        SELECT driver_race, COUNT(*) as search_count
        FROM traffic_stops_log 
        WHERE search_conducted = 1
        GROUP BY driver_race 
        ORDER BY search_count DESC 
        LIMIT 10
    """,
    
    # Demographic-Based Queries
    "age_group_arrest_rate": """
        SELECT 
            CASE 
                WHEN driver_age < 25 THEN 'Under 25'
                WHEN driver_age BETWEEN 25 AND 35 THEN '25-35'
                WHEN driver_age BETWEEN 36 AND 50 THEN '36-50'
                ELSE 'Over 50'
            END as age_group,
            COUNT(*) as total_stops,
            SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) as arrests,
            ROUND(SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as arrest_rate
        FROM traffic_stops_log 
        WHERE driver_age IS NOT NULL
        GROUP BY age_group
        ORDER BY arrest_rate DESC
    """,
    
    "gender_distribution_by_country": """
        SELECT 
            country_name,
            driver_gender,
            COUNT(*) as stop_count
        FROM traffic_stops_log 
        WHERE driver_gender IS NOT NULL
        GROUP BY country_name, driver_gender
        ORDER BY country_name, stop_count DESC
    """,
    
    "race_gender_search_rate": """
        SELECT 
            driver_race,
            driver_gender,
            COUNT(*) as total_stops,
            SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) as searches,
            ROUND(SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as search_rate
        FROM traffic_stops_log 
        WHERE driver_race IS NOT NULL AND driver_gender IS NOT NULL
        GROUP BY driver_race, driver_gender
        ORDER BY search_rate DESC
    """,
    
    # Time & Duration-Based Queries
    "peak_stop_hours": """
        SELECT 
            CAST(strftime('%H', stop_time) AS INTEGER) as hour_of_day,
            COUNT(*) as stop_count
        FROM traffic_stops_log 
        GROUP BY hour_of_day
        ORDER BY stop_count DESC
    """,
    
    "arrest_likelihood_night_stops": """
        SELECT 
            CASE 
                WHEN CAST(strftime('%H', stop_time) AS INTEGER) BETWEEN 20 AND 23 OR 
                     CAST(strftime('%H', stop_time) AS INTEGER) BETWEEN 0 AND 5 THEN 'Night'
                ELSE 'Day'
            END as time_period,
            COUNT(*) as total_stops,
            SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) as arrests,
            ROUND(SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as arrest_rate
        FROM traffic_stops_log 
        GROUP BY time_period
        ORDER BY arrest_rate DESC
    """,
    
    # Violation-Based Queries
    "violations_associated_arrests": """
        SELECT 
            violation,
            COUNT(*) as total_stops,
            SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) as arrests,
            ROUND(SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as arrest_rate
        FROM traffic_stops_log 
        WHERE violation IS NOT NULL
        GROUP BY violation
        HAVING COUNT(*) >= 10
        ORDER BY arrest_rate DESC
        LIMIT 10
    """,
    
    "common_violations_under_25": """
        SELECT 
            violation,
            COUNT(*) as stop_count
        FROM traffic_stops_log 
        WHERE driver_age < 25 AND violation IS NOT NULL
        GROUP BY violation
        ORDER BY stop_count DESC
        LIMIT 10
    """,
    
    "violations_rarely_arrests": """
        SELECT 
            violation,
            COUNT(*) as total_stops,
            SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) as arrests,
            ROUND(SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as arrest_rate
        FROM traffic_stops_log 
        WHERE violation IS NOT NULL
        GROUP BY violation
        HAVING COUNT(*) >= 10
        ORDER BY arrest_rate ASC
        LIMIT 10
    """,
    
    # Location-Based Queries
    "countries_highest_drug_stops": """
        SELECT 
            country_name,
            COUNT(*) as total_stops,
            SUM(CASE WHEN drugs_related_stop = 1 THEN 1 ELSE 0 END) as drug_stops,
            ROUND(SUM(CASE WHEN drugs_related_stop = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as drug_stop_rate
        FROM traffic_stops_log 
        GROUP BY country_name
        ORDER BY drug_stop_rate DESC
        LIMIT 10
    """,
    
    "arrest_rate_by_country_violation": """
        SELECT 
            country_name,
            violation,
            COUNT(*) as total_stops,
            SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) as arrests,
            ROUND(SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as arrest_rate
        FROM traffic_stops_log 
        WHERE country_name IS NOT NULL AND violation IS NOT NULL
        GROUP BY country_name, violation
        HAVING COUNT(*) >= 5
        ORDER BY arrest_rate DESC
    """,
    
    "country_most_searches": """
        SELECT 
            country_name,
            COUNT(*) as total_stops,
            SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) as searches,
            ROUND(SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as search_rate
        FROM traffic_stops_log 
        GROUP BY country_name
        ORDER BY search_rate DESC
        LIMIT 10
    """,
    
    # Complex Queries
    "yearly_breakdown_by_country": """
        SELECT 
            country_name,
            CAST(strftime('%Y', stop_date) AS INTEGER) as year,
            COUNT(*) as total_stops,
            SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) as total_arrests,
            ROUND(SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as arrest_rate
        FROM traffic_stops_log 
        GROUP BY country_name, year
        ORDER BY country_name, year
    """,
    
    "driver_violation_trends_age_race": """
        SELECT 
            driver_race,
            CASE 
                WHEN driver_age < 25 THEN 'Under 25'
                WHEN driver_age BETWEEN 25 AND 35 THEN '25-35'
                WHEN driver_age BETWEEN 36 AND 50 THEN '36-50'
                ELSE 'Over 50'
            END as age_group,
            violation,
            COUNT(*) as stop_count
        FROM traffic_stops_log 
        WHERE driver_race IS NOT NULL AND driver_age IS NOT NULL AND violation IS NOT NULL
        GROUP BY driver_race, age_group, violation
        ORDER BY stop_count DESC
    """,
    
    "temporal_analysis_stops": """
        SELECT 
            CAST(strftime('%Y', stop_date) AS INTEGER) as year,
            CAST(strftime('%m', stop_date) AS INTEGER) as month,
            CAST(strftime('%H', stop_time) AS INTEGER) as hour,
            COUNT(*) as stop_count
        FROM traffic_stops_log 
        GROUP BY year, month, hour
        ORDER BY year, month, hour
    """,
    
    "violations_high_arrest_rates_rank": """
        SELECT 
            violation,
            COUNT(*) as total_stops,
            SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) as arrests,
            ROUND(SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as arrest_rate
        FROM traffic_stops_log 
        WHERE violation IS NOT NULL
        GROUP BY violation
        HAVING COUNT(*) >= 10
        ORDER BY arrest_rate DESC
        LIMIT 10
    """,
    
    "driver_demographics_by_country": """
        SELECT 
            country_name,
            driver_race,
            driver_gender,
            COUNT(*) as stop_count,
            AVG(driver_age) as avg_age
        FROM traffic_stops_log 
        WHERE country_name IS NOT NULL AND driver_race IS NOT NULL AND driver_gender IS NOT NULL
        GROUP BY country_name, driver_race, driver_gender
        ORDER BY country_name, stop_count DESC
    """
}

def get_query(query_name):
    """Get SQL query by name"""
    return QUERIES.get(query_name)

# For backward compatibility
SQL_QUERIES = QUERIES