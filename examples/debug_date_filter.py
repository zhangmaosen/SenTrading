#!/usr/bin/env python3
"""
Debug the date range filtering
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from dateutil.relativedelta import relativedelta
import yfinance as yf
import pandas as pd
from stockstats import wrap

curr_date = "2024-01-31"
look_back_days = 100

curr_date_dt = datetime.strptime(curr_date, "%Y-%m-%d")
before = curr_date_dt - relativedelta(days=look_back_days)

print(f"Before date: {before}")
print(f"Current date: {curr_date_dt}")

# Download data
data = yf.download(
    "IBM",
    start=before.strftime("%Y-%m-%d"),
    end=curr_date,
    multi_level_index=False,
    progress=False,
    auto_adjust=False,
)

print(f"\nDownloaded data shape: {data.shape}")
print(f"Index type: {type(data.index)}")
print(f"Index[0]: {data.index[0]}, type: {type(data.index[0])}")

# Lowercase and wrap
data.columns = data.columns.str.lower()
data = data.reset_index()

print(f"\nAfter reset_index:")
print(f"Columns: {list(data.columns)}")

# Rename Date to date if needed
if 'Date' in data.columns:
    data = data.rename(columns={'Date': 'date'})
    print(f"Renamed 'Date' to 'date'")

print(f"data['date'] type: {type(data['date'].iloc[0])}")
print(f"First date: {data['date'].iloc[0]}")
print(f"Last date: {data['date'].iloc[-1]}")

df = wrap(data)

print(f"\nAfter wrap:")
print(f"df.get('close_50_sma') is not None: {df.get('close_50_sma') is not None}")

indicator_values = df.get('close_50_sma')
print(f"Sample values from close_50_sma:")
print(indicator_values.head())

print(f"\nIterating through rows:")
count = 0
for idx, row in df.iterrows():
    date_val = row.get("date")
    if date_val is None:
        print(f"Row {idx}: date is None")
        continue
    
    # Handle different date formats
    if hasattr(date_val, 'strftime'):
        date_obj = date_val
    else:
        date_obj = pd.to_datetime(date_val)
    
    date_obj_naive = date_obj.replace(tzinfo=None) if hasattr(date_obj, 'tzinfo') else date_obj
    
    value = indicator_values.iloc[idx]
    
    if count < 5:
        print(f"Row {idx}: date={date_obj_naive}, before={before}, curr={curr_date_dt}")
        print(f"  Before check: {before} <= {date_obj_naive} <= {curr_date_dt}")
        print(f"  Result: {before <= date_obj_naive <= curr_date_dt}")
        print(f"  Value: {value} (notna: {pd.notna(value)})")
    
    if before <= date_obj_naive <= curr_date_dt:
        if pd.notna(value):
            count += 1

print(f"\nTotal values in range: {count}")
