# src/etl_pipeline.py

import pandas as pd
import numpy as np
from datetime import datetime
import os

class ETLPipeline:
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
    
    def extract_data(self):
        """Extract data from CSV or Excel file"""
        try:
            file_ext = os.path.splitext(self.data_path)[1].lower()
            
            if file_ext == '.csv':
                self.df = pd.read_csv(self.data_path)
                print(f"✅ CSV data extracted successfully: {self.df.shape}")
            elif file_ext in ['.xlsx', '.xls']:
                self.df = pd.read_excel(self.data_path)
                print(f"✅ Excel data extracted successfully: {self.df.shape}")
            else:
                raise ValueError(f"Unsupported file format: {file_ext}")
            
            return True
        except Exception as e:
            print(f"❌ Data extraction failed: {e}")
            return False
    
    def transform_data(self):
        """Clean and transform data"""
        if self.df is None:
            print("❌ No data to transform")
            return False
        
        try:
            # Drop columns with all missing values
            self.df = self.df.dropna(axis=1, how='all')
            
            # Handle missing values
            self._handle_missing_values()
            
            # Standardize data types
            self._standardize_data_types()
            
            # Create additional features
            self._create_features()
            
            print("✅ Data transformation completed")
            return True
        except Exception as e:
            print(f"❌ Data transformation failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _handle_missing_values(self):
        """Handle missing values using appropriate strategies"""
        # Numeric columns - fill with median
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            self.df[col] = self.df[col].fillna(self.df[col].median())
        
        # Categorical columns - fill with mode
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if not self.df[col].isnull().all():
                mode_val = self.df[col].mode()
                if len(mode_val) > 0:
                    self.df[col] = self.df[col].fillna(mode_val[0])
                else:
                    self.df[col] = self.df[col].fillna('Unknown')
    
    def _standardize_data_types(self):
        """Convert columns to appropriate data types"""
        # Date conversion
        if 'stop_date' in self.df.columns:
            try:
                self.df['stop_date'] = pd.to_datetime(self.df['stop_date'], errors='coerce').dt.date
            except Exception as e:
                print(f"⚠️ Warning: stop_date conversion issue: {e}")
        
        # Time conversion
        if 'stop_time' in self.df.columns:
            try:
                self.df['stop_time'] = self.df['stop_time'].astype(str)
                self.df['stop_time'] = self.df['stop_time'].replace('nan', '00:00')
                self.df['stop_time'] = self.df['stop_time'].replace('NaT', '00:00')
                
                def parse_time(time_str):
                    try:
                        if pd.isna(time_str) or time_str in ['nan', 'NaT', '']:
                            return '00:00'
                        
                        if ':' in str(time_str) and len(str(time_str).split(':')[0]) <= 2:
                            parts = str(time_str).split(':')
                            hour = parts[0].zfill(2)
                            minute = parts[1][:2].zfill(2)
                            return f"{hour}:{minute}"
                        
                        dt = pd.to_datetime(time_str, errors='coerce')
                        if pd.notna(dt):
                            return dt.strftime('%H:%M')
                        
                        return '00:00'
                    except:
                        return '00:00'
                
                self.df['stop_time'] = self.df['stop_time'].apply(parse_time)
                
            except Exception as e:
                print(f"⚠️ Warning: stop_time conversion issue: {e}")
                self.df['stop_time'] = '00:00'
        
        # Boolean conversion
        bool_columns = ['search_conducted', 'is_arrested', 'drugs_related_stop']
        for col in bool_columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].fillna(False).astype(bool).astype(int)
    
    def _create_features(self):
        """Create additional analytical features"""
        if 'driver_age' in self.df.columns:
            try:
                bins = [0, 18, 25, 35, 50, 65, 100]
                labels = ['Under 18', '18-25', '26-35', '36-50', '51-65', '65+']
                self.df['age_group'] = pd.cut(self.df['driver_age'], bins=bins, labels=labels, right=False)
            except Exception as e:
                print(f"⚠️ Warning: age_group creation issue: {e}")
        
        if 'stop_time' in self.df.columns:
            try:
                self.df['hour_of_day'] = self.df['stop_time'].apply(
                    lambda x: int(str(x).split(':')[0]) if ':' in str(x) else 0
                )
                
                def categorize_time(hour):
                    if 0 <= hour < 6:
                        return 'Night'
                    elif 6 <= hour < 12:
                        return 'Morning'
                    elif 12 <= hour < 18:
                        return 'Afternoon'
                    else:
                        return 'Evening'
                
                self.df['time_of_day'] = self.df['hour_of_day'].apply(categorize_time)
                
            except Exception as e:
                print(f"⚠️ Warning: time features creation issue: {e}")
    
    def load_data(self, db_handler, table_name='traffic_stops_log'):
        """Load transformed data into database"""
        try:
            cols_to_drop = ['age_group', 'hour_of_day', 'time_of_day']
            df_to_load = self.df.drop(columns=[col for col in cols_to_drop if col in self.df.columns], errors='ignore')
            
            return db_handler.insert_dataframe(df_to_load, table_name)
        except Exception as e:
            print(f"❌ Data loading failed: {e}")
            return False
    
    def run_pipeline(self, db_handler):
        """Run complete ETL pipeline"""
        print("🚀 Starting ETL Pipeline...")
        
        if not self.extract_data():
            return False
        
        if not self.transform_data():
            return False
        
        if not self.load_data(db_handler):
            return False
        
        print("✅ ETL Pipeline completed successfully")
        return True