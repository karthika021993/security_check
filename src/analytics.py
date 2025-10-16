# src/analytics.py

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class AnalyticsEngine:
    def __init__(self, db_handler):
        self.db_handler = db_handler
    
    def execute_sql_query(self, query_name, **params):
        """Execute predefined SQL queries with error handling"""
        try:
            from database.queries import get_query
            query = get_query(query_name)
            
            if not query:
                print(f"⚠️ Query '{query_name}' not found")
                return pd.DataFrame()
            
            result = self.db_handler.execute_query(query, params)
            
            # Return empty DataFrame if result is None
            if result is None:
                print(f"⚠️ Query '{query_name}' returned None")
                return pd.DataFrame()
            
            return result
            
        except Exception as e:
            print(f"⚠️ Error executing query '{query_name}': {e}")
            return pd.DataFrame()
    
    def create_visualization(self, data, chart_type, **kwargs):
        """Create various visualizations"""
        # Check if data is valid
        if data is None or data.empty:
            return None
        
        try:
            if chart_type == 'bar':
                return px.bar(data, x=data.columns[0], y=data.columns[1], 
                             title=kwargs.get('title', ''))
            
            elif chart_type == 'pie':
                return px.pie(data, names=data.columns[0], values=data.columns[1],
                             title=kwargs.get('title', ''))
            
            elif chart_type == 'line':
                return px.line(data, x=data.columns[0], y=data.columns[1],
                              title=kwargs.get('title', ''))
            
            elif chart_type == 'heatmap':
                return px.imshow(data.corr(), title=kwargs.get('title', ''))
            
            elif chart_type == 'scatter':
                if len(data.columns) >= 3:
                    return px.scatter(data, x=data.columns[0], y=data.columns[1],
                                   size=data.columns[2],
                                   title=kwargs.get('title', ''))
                else:
                    return px.scatter(data, x=data.columns[0], y=data.columns[1],
                                   title=kwargs.get('title', ''))
        except Exception as e:
            print(f"⚠️ Error creating visualization: {e}")
            return None
    
    def get_system_metrics(self):
        """Get key system performance metrics with error handling"""
        metrics = {
            'total_records': 0,
            'arrest_rate': 0,
            'search_rate': 0
        }
        
        try:
            # Total records
            result = self.db_handler.execute_query("SELECT COUNT(*) as total FROM traffic_stops_log")
            if result is not None and not result.empty:
                metrics['total_records'] = int(result.iloc[0, 0])
            
            # Arrest rate
            result = self.db_handler.execute_query("""
                SELECT ROUND(SUM(CASE WHEN is_arrested = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as arrest_rate 
                FROM traffic_stops_log
            """)
            if result is not None and not result.empty:
                metrics['arrest_rate'] = float(result.iloc[0, 0]) if result.iloc[0, 0] is not None else 0
            
            # Search rate
            result = self.db_handler.execute_query("""
                SELECT ROUND(SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as search_rate 
                FROM traffic_stops_log
            """)
            if result is not None and not result.empty:
                metrics['search_rate'] = float(result.iloc[0, 0]) if result.iloc[0, 0] is not None else 0
            
        except Exception as e:
            print(f"⚠️ Error getting system metrics: {e}")
        
        return metrics