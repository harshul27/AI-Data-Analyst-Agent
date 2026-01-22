# tools.py - Enhanced Data Analysis Tools
import pandas as pd
import os
import datetime
import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict, Optional, Any
from langchain_core.tools import tool
import json

# Global dataset storage (will be managed per session in Streamlit)
DATA = None
DATA_PATH = None

def get_data():
    """Get current dataset - used by tools"""
    return DATA

def set_data(df, path):
    """Set current dataset - used by Streamlit app"""
    global DATA, DATA_PATH
    DATA = df
    DATA_PATH = path

@tool
def load_dataset(path: str) -> str:
    """Load a CSV or Excel dataset from a file path.
    
    Args:
        path: Path to the CSV or Excel file
        
    Returns:
        Status message with dataset dimensions
    """
    global DATA, DATA_PATH
    try:
        if not os.path.exists(path):
            return f"Error: File not found at {path}"
        
        # Detect file type and load accordingly
        if path.endswith('.xlsx') or path.endswith('.xls'):
            df = pd.read_excel(path)
        else:
            df = pd.read_csv(path, low_memory=False)
        
        # Auto-detect and convert data types
        df = auto_convert_types(df)
        
        DATA = df
        DATA_PATH = path
        
        return f"Dataset loaded successfully: {len(df)} rows, {len(df.columns)} columns. Columns: {', '.join(df.columns.tolist()[:10])}"
    except Exception as e:
        return f"Error loading dataset: {str(e)}"

def auto_convert_types(df: pd.DataFrame) -> pd.DataFrame:
    """Automatically convert column types based on content"""
    df = df.copy()
    
    for col in df.columns:
        # Try datetime conversion for date-like columns
        if any(keyword in col.lower() for keyword in ['date', 'time', 'timestamp']):
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
                continue
            except:
                pass
        
        # Try numeric conversion for object columns
        if df[col].dtype == 'object':
            # Try numeric first
            numeric_series = pd.to_numeric(df[col], errors='coerce')
            if numeric_series.notna().sum() / len(df) > 0.5:  # If >50% numeric
                df[col] = numeric_series
            # Keep as string otherwise
    
    return df

@tool
def list_columns() -> List[str]:
    """List all column names in the current dataset."""
    if DATA is None:
        return ["No dataset loaded. Use load_dataset(path) first."]
    return list(DATA.columns)

@tool
def describe_data() -> Dict[str, Any]:
    """Get statistical summary of the dataset including data types, null counts, and basic statistics."""
    if DATA is None:
        return {"error": "No dataset loaded. Use load_dataset(path) first."}
    
    try:
        info = {
            "shape": {"rows": len(DATA), "columns": len(DATA.columns)},
            "columns": {col: str(DATA[col].dtype) for col in DATA.columns},
            "null_counts": DATA.isnull().sum().to_dict(),
            "numeric_summary": DATA.describe().to_dict() if len(DATA.select_dtypes(include=[np.number]).columns) > 0 else {}
        }
        return info
    except Exception as e:
        return {"error": f"Error describing data: {str(e)}"}

@tool
def query_data(expression: str) -> List[Dict]:
    """Run a pandas query expression to filter the dataset.
    
    Args:
        expression: A pandas query expression (e.g., 'price > 500000', 'bedrooms == 3')
        
    Returns:
        List of dictionaries representing filtered rows (limited to 100 rows)
    """
    if DATA is None:
        return [{"error": "No dataset loaded. Use load_dataset(path) first."}]
    
    try:
        df = DATA.query(expression).copy()
        return df.head(100).to_dict(orient='records')
    except Exception as e:
        return [{"error": f"Query error: {str(e)}"}]

@tool
def quick_stats(column: str, metric: str = "avg") -> Dict[str, Any]:
    """Calculate statistics for a numeric column.
    
    Args:
        column: Name of the column to analyze
        metric: One of 'sum', 'avg', 'mean', 'min', 'max', 'median', 'std', 'count'
        
    Returns:
        Dictionary with the calculated statistic
    """
    if DATA is None:
        return {"error": "No dataset loaded. Use load_dataset(path) first."}
    
    if column not in DATA.columns:
        return {"error": f"Column '{column}' not found. Available columns: {', '.join(DATA.columns.tolist())}"}
    
    try:
        series = pd.to_numeric(DATA[column], errors='coerce')
        
        if metric in ["avg", "mean"]:
            val = series.mean()
        elif metric == "sum":
            val = series.sum()
        elif metric == "min":
            val = series.min()
        elif metric == "max":
            val = series.max()
        elif metric == "median":
            val = series.median()
        elif metric == "std":
            val = series.std()
        elif metric == "count":
            val = series.count()
        else:
            return {"error": f"Metric must be one of: sum, avg, mean, min, max, median, std, count"}
        
        return {metric: float(val) if pd.notna(val) else None, "column": column}
    except Exception as e:
        return {"error": f"Error calculating stats: {str(e)}"}

@tool
def groupby_agg(group_by: str, agg_column: str, agg_func: str = "mean") -> List[Dict]:
    """Group data by a column and aggregate another column.
    
    Args:
        group_by: Column name to group by
        agg_column: Column name to aggregate
        agg_func: Aggregation function ('mean', 'sum', 'count', 'min', 'max')
        
    Returns:
        List of dictionaries with grouped results
    """
    if DATA is None:
        return [{"error": "No dataset loaded. Use load_dataset(path) first."}]
    
    try:
        if group_by not in DATA.columns:
            return [{"error": f"Group column '{group_by}' not found"}]
        if agg_column not in DATA.columns:
            return [{"error": f"Aggregate column '{agg_column}' not found"}]
        
        numeric_col = pd.to_numeric(DATA[agg_column], errors='coerce')
        
        if agg_func == "mean":
            result = DATA.groupby(group_by)[agg_column].mean()
        elif agg_func == "sum":
            result = DATA.groupby(group_by)[agg_column].sum()
        elif agg_func == "count":
            result = DATA.groupby(group_by)[agg_column].count()
        elif agg_func == "min":
            result = DATA.groupby(group_by)[agg_column].min()
        elif agg_func == "max":
            result = DATA.groupby(group_by)[agg_column].max()
        else:
            return [{"error": f"Aggregation function must be: mean, sum, count, min, max"}]
        
        return result.reset_index().to_dict(orient='records')
    except Exception as e:
        return [{"error": f"Groupby error: {str(e)}"}]

@tool
def plot_timeseries(column: str, date_column: Optional[str] = None) -> str:
    """Create a time series plot for a numeric column.
    
    Args:
        column: Name of the numeric column to plot
        date_column: Optional name of the date column (auto-detected if not provided)
        
    Returns:
        Path to the saved chart image
    """
    if DATA is None:
        return "Error: No dataset loaded. Use load_dataset(path) first."
    
    if column not in DATA.columns:
        return f"Error: Column '{column}' not found."
    
    try:
        # Find date column if not provided
        if date_column is None:
            datetime_cols = DATA.select_dtypes(include=["datetime64"]).columns
            if len(datetime_cols) == 0:
                return "Error: No datetime column found. Please specify date_column parameter."
            date_column = datetime_cols[0]
        
        if date_column not in DATA.columns:
            return f"Error: Date column '{date_column}' not found."
        
        # Group by date and aggregate
        numeric_series = pd.to_numeric(DATA[column], errors='coerce')
        grouped = DATA.groupby(date_column)[column].apply(lambda x: pd.to_numeric(x, errors='coerce').sum())
        
        # Create plot
        plt.figure(figsize=(12, 6))
        plt.plot(grouped.index, grouped.values, linewidth=2)
        plt.title(f"{column} Over Time", fontsize=14, fontweight='bold')
        plt.xlabel("Date", fontsize=12)
        plt.ylabel(column, fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        # Save chart
        os.makedirs("charts", exist_ok=True)
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        path = f"charts/{column}_{timestamp}.png"
        plt.savefig(path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return path
    except Exception as e:
        return f"Error creating plot: {str(e)}"

@tool
def plot_distribution(column: str) -> str:
    """Create a distribution/histogram plot for a numeric column.
    
    Args:
        column: Name of the numeric column to plot
        
    Returns:
        Path to the saved chart image
    """
    if DATA is None:
        return "Error: No dataset loaded. Use load_dataset(path) first."
    
    if column not in DATA.columns:
        return f"Error: Column '{column}' not found."
    
    try:
        numeric_series = pd.to_numeric(DATA[column], errors='coerce').dropna()
        
        if len(numeric_series) == 0:
            return "Error: No valid numeric data in column."
        
        plt.figure(figsize=(10, 6))
        plt.hist(numeric_series, bins=30, edgecolor='black', alpha=0.7)
        plt.title(f"Distribution of {column}", fontsize=14, fontweight='bold')
        plt.xlabel(column, fontsize=12)
        plt.ylabel("Frequency", fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        os.makedirs("charts", exist_ok=True)
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        path = f"charts/{column}_distribution_{timestamp}.png"
        plt.savefig(path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return path
    except Exception as e:
        return f"Error creating distribution plot: {str(e)}"

@tool
def correlation_matrix(columns: Optional[str] = None) -> Dict[str, Any]:
    """Calculate correlation matrix for numeric columns.
    
    Args:
        columns: Optional comma-separated list of column names (uses all numeric columns if not provided)
        
    Returns:
        Correlation matrix as dictionary
    """
    if DATA is None:
        return {"error": "No dataset loaded. Use load_dataset(path) first."}
    
    try:
        if columns:
            col_list = [c.strip() for c in columns.split(',')]
            df_subset = DATA[col_list]
        else:
            df_subset = DATA.select_dtypes(include=[np.number])
        
        if df_subset.empty:
            return {"error": "No numeric columns found for correlation."}
        
        corr_matrix = df_subset.corr()
        return corr_matrix.round(3).to_dict()
    except Exception as e:
        return {"error": f"Error calculating correlation: {str(e)}"}

@tool
def value_counts(column: str, top_n: int = 20) -> Dict[str, int]:
    """Get value counts for a categorical column.
    
    Args:
        column: Name of the column
        top_n: Number of top values to return
        
    Returns:
        Dictionary of value counts
    """
    if DATA is None:
        return {"error": "No dataset loaded. Use load_dataset(path) first."}
    
    if column not in DATA.columns:
        return {"error": f"Column '{column}' not found."}
    
    try:
        counts = DATA[column].value_counts().head(top_n)
        return counts.to_dict()
    except Exception as e:
        return {"error": f"Error getting value counts: {str(e)}"}

@tool
def save_log(text: str) -> str:
    """Save conversation or analysis log to a file.
    
    Args:
        text: Text content to save
        
    Returns:
        Path to the saved log file
    """
    try:
        os.makedirs("logs", exist_ok=True)
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        fname = f"logs/log_{timestamp}.txt"
        with open(fname, "w", encoding='utf-8') as f:
            f.write(text)
        return fname
    except Exception as e:
        return f"Error saving log: {str(e)}"

def get_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """Get a summary of the dataset for display in Streamlit."""
    if df is None or df.empty:
        return {"error": "No data available"}
    
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
        "dtypes": {col: str(df[col].dtype) for col in df.columns},
        "null_counts": df.isnull().sum().to_dict(),
        "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024**2, 2)
    }

# Export all tools for LangChain
tools = [
    load_dataset,
    list_columns,
    describe_data,
    query_data,
    quick_stats,
    groupby_agg,
    plot_timeseries,
    plot_distribution,
    correlation_matrix,
    value_counts,
    save_log
]
