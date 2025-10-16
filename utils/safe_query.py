# utils/safe_query.py

import pandas as pd

def safe_query_result(result, default=None):
    """
    Safely handle query results that might be None or empty
    
    Args:
        result: Query result (could be None or DataFrame)
        default: Default value to return if result is invalid
    
    Returns:
        DataFrame or default value
    """
    if result is None:
        return pd.DataFrame() if default is None else default
    
    if not isinstance(result, pd.DataFrame):
        return pd.DataFrame() if default is None else default
    
    return result

def safe_get_value(df, row=0, col=0, default=0):
    """
    Safely get a value from DataFrame
    
    Args:
        df: DataFrame
        row: Row index
        col: Column index or name
        default: Default value if access fails
    
    Returns:
        Value or default
    """
    try:
        if df is None or df.empty:
            return default
        
        if isinstance(col, str):
            return df.iloc[row][col]
        else:
            return df.iloc[row, col]
    except:
        return default

def safe_count(df):
    """
    Safely get count of rows in DataFrame
    
    Args:
        df: DataFrame
    
    Returns:
        Number of rows or 0
    """
    if df is None or not isinstance(df, pd.DataFrame):
        return 0
    return len(df)