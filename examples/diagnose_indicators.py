#!/usr/bin/env python3
"""
Diagnostic script for get_indicators issue
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import yfinance as yf
import pandas as pd
from stockstats import wrap

def diagnose_indicator_issue():
    """Diagnose the indicator calculation issue"""
    
    symbol = "IBM"
    indicator = "close_50_sma"
    curr_date = "2024-01-31"
    look_back_days = 30
    
    print("=" * 80)
    print("DIAGNOSTIC: get_indicators Issue")
    print("=" * 80)
    
    curr_date_dt = datetime.strptime(curr_date, "%Y-%m-%d")
    before = curr_date_dt - relativedelta(days=look_back_days)
    
    print(f"\n1. Parameters:")
    print(f"   Symbol: {symbol}")
    print(f"   Indicator: {indicator}")
    print(f"   Current date: {curr_date}")
    print(f"   Look back days: {look_back_days}")
    print(f"   Start date: {before.strftime('%Y-%m-%d')}")
    print(f"   End date: {curr_date}")
    
    # Download data
    print(f"\n2. Downloading data from {before.strftime('%Y-%m-%d')} to {curr_date}...")
    data = yf.download(
        symbol,
        start=before.strftime("%Y-%m-%d"),
        end=curr_date,
        multi_level_index=False,
        progress=False,
        auto_adjust=False,
    )
    
    print(f"   Downloaded {len(data)} rows")
    print(f"   Columns: {list(data.columns)}")
    print(f"\n   First few rows:")
    print(data.head())
    
    # Reset index and prepare for stockstats
    data = data.reset_index()
    print(f"\n3. After reset_index:")
    print(f"   Shape: {data.shape}")
    print(f"   Columns: {list(data.columns)}")
    print(f"   First row:\n{data.iloc[0]}")
    
    # Apply stockstats wrap
    print(f"\n4. Applying stockstats.wrap()...")
    df = wrap(data)
    print(f"   Available indicators after wrap:")
    available_cols = [col for col in df.columns if not col.startswith('_')]
    for i, col in enumerate(available_cols):
        if i < 20:  # Show first 20
            print(f"     - {col}")
    
    # Check if indicator exists
    print(f"\n5. Checking for indicator '{indicator}':")
    if indicator in df.columns:
        print(f"   ✓ Found '{indicator}' in dataframe")
        non_null_count = df[indicator].notna().sum()
        print(f"   Non-null values: {non_null_count}/{len(df)}")
        print(f"\n   Sample values:")
        print(df[['Date', 'Close', indicator]].head(10))
    else:
        print(f"   ✗ '{indicator}' NOT FOUND in dataframe")
        print(f"   Available columns: {list(df.columns)[:10]}...")
    
    print(f"\n6. Issue Analysis:")
    print(f"   Problem: To calculate a 50-day SMA, you need at least 50 data points")
    print(f"   Available data points: {len(data)}")
    print(f"   Required data points: 50")
    print(f"   Current look_back_days: {look_back_days} days")
    print(f"   → SOLUTION: Increase look_back_days to at least 60-80 to ensure")
    print(f"      enough historical data for 50-day SMA calculation")

if __name__ == "__main__":
    diagnose_indicator_issue()
