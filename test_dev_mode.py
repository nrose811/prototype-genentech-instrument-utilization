"""Quick test script to verify development mode works."""
import os
from datetime import date, timedelta

# Set development mode
os.environ["DEVELOPMENT_MODE"] = "true"

from ts_data_app_instrument_tracking.mock_data import generate_mock_data
from ts_data_app_instrument_tracking.constants import DEVELOPMENT_MODE

print(f"Development Mode: {DEVELOPMENT_MODE}")
print("\nGenerating mock data...")

# Generate some mock data
min_date = (date.today() - timedelta(days=30)).strftime("%Y-%m-%d")
max_date = date.today().strftime("%Y-%m-%d")

data = generate_mock_data(min_date=min_date, max_date=max_date, num_records=50)

print(f"\nGenerated {len(data)} records")
print(f"\nColumns: {list(data.columns)}")
print(f"\nFirst few records:")
print(data.head())

print(f"\nInstrument types: {data['instrument_type'].unique()}")
print(f"Source types: {data['source_type'].unique()}")
print(f"File categories: {data['file_category'].unique()}")

print("\n✅ Mock data generation successful!")

