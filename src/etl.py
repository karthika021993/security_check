# src/etl.py
import pandas as pd
from sqlalchemy import create_engine
from config.database_config import DATABASE_CONFIG

def extract_data(file_path):
    """Extract data from Excel file."""
    return pd.read_excel(file_path)

def transform_data(df):
    """Transform the data: clean and preprocess."""
    # Drop columns with all missing values
    df.dropna(axis=1, how='all', inplace=True)
    
    # Handle missing values: for numeric columns, fill with median; for categorical, with mode
    for col in df.columns:
        if df[col].dtype in ['int64', 'float64']:
            df[col].fillna(df[col].median(), inplace=True)
        else:
            df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 'Unknown', inplace=True)
    
    # Convert date and time columns to appropriate types
    if 'stop_date' in df.columns:
        df['stop_date'] = pd.to_datetime(df['stop_date']).dt.date
    if 'stop_time' in df.columns:
        df['stop_time'] = pd.to_datetime(df['stop_time'], format='%H:%M').dt.time
    
    return df

def load_data(df, engine, table_name='traffic_stops_log'):
    """Load data into the database."""
    df.to_sql(table_name, engine, if_exists='replace', index=False)

def main():
    # Create database engine
    engine = create_engine(
        f"{DATABASE_CONFIG['drivername']}://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
    )
    
    # Extract
    file_path = '../data/traffic_stops.xlsx'
    df = extract_data(file_path)
    
    # Transform
    df = transform_data(df)
    
    # Load
    load_data(df, engine)
    print("Data loaded successfully.")

if __name__ == '__main__':
    main()