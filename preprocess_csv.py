import pandas as pd
import isodate
from datetime import datetime
import re

def parse_duration_to_minutes(d):
    if pd.isnull(d) or d == "":
        return 0
    try:
        if d.startswith("PT"):
            return isodate.parse_duration(d).total_seconds() / 60
        if ":" in d:
            parts = list(map(int, d.split(":")))
            if len(parts) == 3:
                return parts[0]*60 + parts[1] + parts[2]/60
            elif len(parts) == 2:
                return parts[0] + parts[1]/60
        return float(d)
    except:
        return 0

def parse_views(v):
    if pd.isnull(v) or v == "":
        return 1
    if isinstance(v, str):
        v = v.replace(",", "").lower()
        try:
            if "k" in v:
                return float(v.replace("k",""))*1_000
            elif "m" in v:
                return float(v.replace("m",""))*1_000_000
            elif "b" in v:
                return float(v.replace("b",""))*1_000_000_000
            else:
                return float(v)
        except:
            return 1
    return float(v)

def preprocess_scraped_csv(df):
    df = df.copy()

    # Convert numeric
    df['views'] = df['views'].apply(parse_views).apply(lambda x: max(x, 1))

    # Parse upload_date
    df['upload_date'] = pd.to_datetime(df['upload_date'], errors='coerce')
    df['year'] = df['upload_date'].dt.year
    df['month'] = df['upload_date'].dt.month
    df['day_of_week'] = df['upload_date'].dt.dayofweek

    # Parse duration
    df['duration_min'] = df['duration'].apply(parse_duration_to_minutes)
    df = df.drop(columns=['duration'])

    # Clean text columns
    for col in ['title', 'channel', 'category', 'tags', 'url']:
        df[col] = df[col].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x.strip()))

    # Encode category
    df['category_encoded'] = pd.factorize(df['category'])[0]

    # Remove empty titles
    df = df[df['title'] != ""]

    return df