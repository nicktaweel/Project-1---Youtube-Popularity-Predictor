import pandas as pd
from datetime import datetime, timezone

def feature_engineering(df):
    df = df.copy()

    # Safety checks
    df['tags'] = df['tags'].apply(lambda x: x if isinstance(x, list) else [])
    df['title'] = df['title'].fillna('')
    df['description'] = df['description'].fillna('')

    # Time-based features
    df['days_since_publish'] = df['publish_date'].apply(
        lambda d: (datetime.now(timezone.utc) - d).days if not pd.isnull(d) else None
    )

    # Text/metadata features
    df['title_length'] = df['title'].apply(len)
    df['description_length'] = df['description'].apply(len)
    df['num_tags'] = df['tags'].apply(len)

    # Keyword features
    keywords = ["official", "live", "review", "trailer", "music", "shorts"]
    for kw in keywords:
        df[f"kw_{kw}"] = df['title'].str.lower().apply(lambda t: 1 if kw in t else 0)

    df['has_shorts'] = df['title'].str.contains("#shorts", case=False, na=False).astype(int)

    print(f"Feature engineering complete. Generated {len(df.columns)} columns.")
    return df










