import pandas as pd
from datetime import datetime

def feature_engineering_scraped(df):
    df = df.copy()

    # Tags as lists
    df['tags'] = df['tags'].apply(lambda x: [t.strip() for t in x.split(',')] if x else [])

    # Text features
    df['title_length'] = df['title'].apply(len)
    df['num_tags'] = df['tags'].apply(len)

    # Days since publish
    df['days_since_publish'] = df['upload_date'].apply(
        lambda d: (datetime.now() - d).days if pd.notnull(d) else None
    )

    # Keywords
    keywords = ["official", "live", "review", "trailer", "music", "shorts"]
    for kw in keywords:
        df[f"kw_{kw}"] = df['title'].apply(lambda t: 1 if kw in t.lower() else 0)

    df['has_shorts'] = df['title'].apply(lambda t: 1 if "#shorts" in t.lower() else 0)

    return df




