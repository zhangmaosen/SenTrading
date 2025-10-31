#!/usr/bin/env python3
"""
Advanced diagnostic for stockstats SMA calculation
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from dateutil.relativedelta import relativedelta
import yfinance as yf
import pandas as pd
from stockstats import wrap

def advanced_diagnostic():
    """Advanced diagnostic to understand stockstats behavior"""
    
    symbol = "IBM"
    curr_date = "2024-01-31"
    look_back_days = 100
    
    print("=" * 80)
    print("ADVANCED DIAGNOSTIC: stockstats SMA Calculation")
    print("=" * 80)
    
    curr_date_dt = datetime.strptime(curr_date, "%Y-%m-%d")
    before = curr_date_dt - relativedelta(days=look_back_days)
    
    # Download data
    print(f"\n1. Downloading data...")
    data = yf.download(
        symbol,
        start=before.strftime("%Y-%m-%d"),
        end=curr_date,
        multi_level_index=False,
        progress=False,
        auto_adjust=False,
    )
    
    print(f"   Data shape: {data.shape}")
    print(f"   Index type: {type(data.index)}")
    print(f"   Columns: {list(data.columns)}")
    print(f"   First date: {data.index[0]}")
    print(f"   Last date: {data.index[-1]}")
    
    # Method 1: Reset index (current approach)
    print(f"\n2. Method 1: Reset index (current approach)...")
    data1 = data.reset_index()
    print(f"   Columns: {list(data1.columns)}")
    df1 = wrap(data1)
    print(f"   After wrap columns (first 15): {list(df1.columns)[:15]}")
    
    # Check for various SMA column names
    sma_variants = ['close_50_sma', 'Close_50_sma', 'CLOSE_50_SMA', 
                    'close_50', 'Close_50', 'sma_50', 'SMA_50',
                    'sma']
    print(f"\n3. Looking for SMA variants...")
    for variant in sma_variants:
        if variant in df1.columns:
            print(f"   ✓ Found: {variant}")
            non_null = df1[variant].notna().sum()
            print(f"     Non-null values: {non_null}/{len(df1)}")
    
    # Get all columns that contain 'sma' or 'SMA'
    sma_cols = [col for col in df1.columns if 'sma' in col.lower()]
    print(f"\n4. All SMA-related columns: {sma_cols}")
    
    # Method 2: Keep datetime index
    print(f"\n5. Method 2: Keep datetime index...")
    data2 = data.copy()
    data2.columns = data2.columns.str.lower()
    print(f"   Columns: {list(data2.columns)}")
    df2 = wrap(data2)
    print(f"   After wrap columns (first 15): {list(df2.columns)[:15]}")
    sma_cols2 = [col for col in df2.columns if 'sma' in col.lower()]
    print(f"   All SMA-related columns: {sma_cols2}")
    
    # Method 3: Explicit lowercase and manual SMA calculation
    print(f"\n6. Method 3: Manual SMA check with stockstats...")
    data3 = data.copy()
    data3.columns = data3.columns.str.lower()
    
    # Try direct stockstats wrap
    df3 = wrap(data3)
    print(f"   Accessing via attribute access...")
    try:
        sma_50 = df3.get('close_50_sma')
        if sma_50 is not None:
            print(f"   ✓ Got close_50_sma via get()")
            print(f"   Non-null values: {sma_50.notna().sum()}")
        else:
            print(f"   ✗ close_50_sma is None")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Show what's actually available
    print(f"\n7. Full list of available columns in df3:")
    for i, col in enumerate(sorted(df3.columns)):
        if i < 30:
            print(f"   {i+1}. {col}")

if __name__ == "__main__":
    advanced_diagnostic()
