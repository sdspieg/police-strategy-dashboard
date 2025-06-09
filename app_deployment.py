# This is a deployment-ready version that uses pre-processed summary data
# Copy this to app.py when deploying if you want to use summary data instead of raw JSONL

import os
import json
import pandas as pd
import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px
import plotly.graph_objects as go

print("✅ Libraries imported successfully.")

# --- COLOR SCHEME DEFINITION ---
COLOR_PALETTE = px.colors.qualitative.Dark24 + px.colors.qualitative.Light24

def get_country_color_map(countries):
    """Assign consistent colors to countries"""
    unique_countries = sorted(list(set(countries)))
    color_map = {}
    for i, country in enumerate(unique_countries):
        color_map[country] = COLOR_PALETTE[i % len(COLOR_PALETTE)]
    return color_map

# --- DATA LOADING ---
# Try to load from summary file first (for deployment)
# Falls back to processing JSONL files if summary doesn't exist

def load_data():
    """Load data from summary file or process JSONL files"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    summary_file = os.path.join(base_dir, 'police_data_summary.json')
    
    # Try loading from summary file first
    if os.path.exists(summary_file):
        print(f"📁 Loading from summary file: {summary_file}")
        df = pd.read_json(summary_file)
        print(f"✅ Loaded {len(df)} agencies from summary")
        return df
    
    # If no summary, try to create it
    print("⚠️ No summary file found. Creating from JSONL files...")
    
    # Import the prepare script functions
    try:
        from prepare_deployment_data import process_data_directory
        
        # Try different possible data locations
        possible_dirs = [
            os.path.join(base_dir, '..', '..', 'scraped_Google Search_metadata'),
            os.path.join(base_dir, '..', 'scraped_Google Search_metadata'),
            os.path.join(base_dir, 'scraped_Google Search_metadata'),
        ]
        
        for data_dir in possible_dirs:
            if os.path.exists(data_dir):
                print(f"Found data directory: {data_dir}")
                df = process_data_directory(data_dir)
                # Save for next time
                df.to_json(summary_file, orient='records', indent=2)
                return df
        
        print("❌ No data directory found!")
        return pd.DataFrame(columns=['source', 'country', 'rows', 'attachments'])
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return pd.DataFrame(columns=['source', 'country', 'rows', 'attachments'])

# Load the data
df = load_data()

# Initialize the Dash application
app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server

# The rest of the app code remains the same...
# (Copy all the layout and callback code from the original app.py)