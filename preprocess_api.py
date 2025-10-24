import pandas as pd
import isodate
from datetime import datetime

def parse_duration_to_minutes(d):
    if pd.isnull(d):
        return 0
    try:
        if isinstance(d, str) and d.startswith("PT"):
            td = isodate.parse_duration(d)
            return td.total_seconds() / 60
        if isinstance(d, str) and ":" in d:
            parts = list(map(int, d.split(":")))
            if len(parts) == 3:
                return parts[0]*60 + parts[1] + parts[2]/60
            elif len(parts) == 2:
                return parts[0] + parts[1]/60
        return float(d)
    except:
        return 0

def preprocess_data(df):
    df = df.copy()

    for col in ['views', 'likes', 'comments']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    if 'publish_date' in df.columns:
        df['publish_date'] = pd.to_datetime(df['publish_date'], errors='coerce')
        df['year'] = df['publish_date'].dt.year
        df['month'] = df['publish_date'].dt.month
        df['day_of_week'] = df['publish_date'].dt.dayofweek
    else:
        df['publish_date'] = pd.NaT
        df['year'] = df['month'] = df['day_of_week'] = None

    if 'duration' in df.columns:
        df['duration_min'] = df['duration'].apply(parse_duration_to_minutes)
        df = df.drop(columns=['duration'])
    else:
        df['duration_min'] = 0

    if all(c in df.columns for c in ['likes','comments','views']):
        df['engagement_rate'] = df.apply(
            lambda x: (x['likes'] + x['comments']) / x['views'] if x['views'] > 0 else 0,
            axis=1
        )
    else:
        df['engagement_rate'] = 0

    if 'views' in df.columns:
        df = df[df['views'] > 0]
    if 'title' in df.columns:
        df = df[df['title'].notna()]

    print(f"Preprocessing complete: {len(df)} records, {len(df.columns)} columns.")
    print(f"Columns: {list(df.columns)}")
    return df















