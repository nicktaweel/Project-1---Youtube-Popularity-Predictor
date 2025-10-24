from preprocess_api import preprocess_data
from features_api import feature_engineering
from model_api import train_model
from visualize import plot_predictions, plot_feature_importance, plot_engagement_trends
from api_fetch import fetch_youtube_api_data
import pandas as pd
from preprocess_csv import preprocess_scraped_csv
from features_csv import feature_engineering_scraped
from model_csv import train_model_scraped

def load_scraped_csv(filepath):
    """
    Safely loads a web-scraped YouTube CSV.
    Handles commas inside quotes, missing values, and ensures all columns exist.
    """
    df = pd.read_csv(filepath, quotechar='"', encoding="utf-8")

    # Ensure expected columns exist
    expected_cols = [
        "video_id", "title", "channel", "views",
        "upload_date", "duration", "category", "tags", "url"
    ]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = ""

    # Remove newlines and strip spaces
    df = df.applymap(lambda x: str(x).replace("\n", " ").strip() if pd.notnull(x) else "")

    return df

def run_api_pipeline(df, label="API"):
    df = preprocess_data(df)
    df = feature_engineering(df)
    model, metrics, X_test, y_test, y_pred = train_model(df, target="engagement_rate")

    print(f"\nResults for {label} (Random Forest Model)")
    print(f"R²: {metrics['r2']:.3f}, RMSE: {metrics['rmse']:.3f}, MAE: {metrics['mae']:.3f}")

    plot_predictions(y_test, y_pred, label=f"{label} Model")

    features = [
        col for col in df.columns
        if col not in ["video_id", "title", "description", "tags", "publish_date", "engagement_rate"]
    ]
    importance_series = pd.Series(model.feature_importances_, index=features)

    plot_feature_importance(importance_series, label=f"{label} Model")
    plot_engagement_trends(df)

    return df

def run_csv_pipeline(filepath, target="views"):
    df = load_scraped_csv(filepath)
    df = preprocess_scraped_csv(df)
    df = feature_engineering_scraped(df)
    model, metrics, X_test, y_test, y_pred = train_model_scraped(df, target=target)

    print(f"R²: {metrics['r2']:.3f}, RMSE: {metrics['rmse']:.3f}, MAE: {metrics['mae']:.3f}")
    return df, model, metrics, X_test, y_test, y_pred


def main():

    # API Pipeline
    try:
        api_key = "AIzaSyCgfgV6hZpL50q6VWeboUswwEwXlivHBwQ"
        print("Running API Pipeline")
        df_api = fetch_youtube_api_data(api_key, total_videos=3000)
        if len(df_api) >= 10:
            run_api_pipeline(df_api)
        else:
            print("Not enough API data. Skipping API pipeline.")
    except Exception as e:
        print(f"API pipeline failed: {e}")

    # Scraper Pipeline
    try:
        df_scraped = pd.read_csv("youtube_dataset_clean.csv")
        if len(df_scraped) >= 10:
            run_csv_pipeline(df_scraped)
        else:
            print("Not enough scraped data. Skipping CSV pipeline.")
    except Exception as e:
        print(f"CSV pipeline failed: {e}")


if __name__ == "__main__":
    main()







