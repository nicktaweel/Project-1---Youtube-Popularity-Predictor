# datatest_preview_features.py
import pandas as pd
from preprocess_api import preprocess_data
from features_api import feature_engineering
from api_fetch import fetch_youtube_api_data

def main():
    api_key = "AIzaSyCgfgV6hZpL50q6VWeboUswwEwXlivHBwQ"  # replace with a valid API key

    # Fetch a small sample for testing
    try:
        df_api = fetch_youtube_api_data(api_key, total_videos=5)
    except Exception as e:
        print(f"⚠️ API fetch failed: {e}")
        return

    # --- Preprocess ---
    df_api = preprocess_data(df_api)

    # --- Feature Engineering ---
    df_api = feature_engineering(df_api)

    # Set display options to show full content
    pd.set_option('display.max_columns', None)
    pd.set_option('display.max_colwidth', None)
    pd.set_option('display.width', 300)

    # Print results
    print("\nSample of Preprocessed + Feature-Engineered API Data")
    print(df_api.head(10))
    print(f"\nColumns: {list(df_api.columns)}")
    print(f"Number of records: {len(df_api)}")

if __name__ == "__main__":
    main()
