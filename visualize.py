import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

def plot_predictions(y_true, y_pred, label="Model"):
    # Scatter plot of actual vs predicted values.
    plt.figure(figsize=(6,6))
    sns.scatterplot(x=y_true, y=y_pred, alpha=0.3)
    plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], 'r--')
    plt.xlabel("Actual")
    plt.ylabel("Predicted")
    plt.title(f"Predicted vs Actual ({label})")
    plt.tight_layout()
    plt.show()


def compare_model_performance(results_list):

    # Compare accuracy metrics between multiple models.

    df = pd.DataFrame(results_list)
    plt.figure(figsize=(6,4))
    sns.barplot(data=df, x='dataset', y='r2', hue='model')
    plt.title("Model Comparison (R² Score)")
    plt.ylabel("R² Score")
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(6,4))
    sns.barplot(data=df, x='dataset', y='rmse', hue='model')
    plt.title("Model Comparison (RMSE)")
    plt.ylabel("RMSE")
    plt.tight_layout()
    plt.show()


def plot_feature_importance(importance_df, label="Model"):

    # Visualize feature importance for one model.

    if isinstance(importance_df, pd.Series):
        importance_df = importance_df.sort_values(ascending=False).reset_index()
        importance_df.columns = ["Feature", "Importance"]

    plt.figure(figsize=(8,5))
    sns.barplot(x="Importance", y="Feature", data=importance_df)
    plt.title(f"Feature Importance - {label}")
    plt.tight_layout()
    plt.show()


def plot_engagement_trends(df):

    # Visualize engagement trends by category, video length, and upload time.

    # Engagement by category
    plt.figure(figsize=(8,5))
    sns.boxplot(x='category_encoded', y='engagement_rate', data=df)
    plt.title("Engagement Rate by Category")
    plt.tight_layout()
    plt.show()

    # Engagement by video length
    plt.figure(figsize=(8,5))
    sns.scatterplot(x='duration_min', y='engagement_rate', data=df, alpha=0.5)
    plt.title("Engagement vs Video Length (minutes)")
    plt.tight_layout()
    plt.show()

    # Engagement over time (recency)
    plt.figure(figsize=(8,5))
    sns.scatterplot(x='days_since_publish', y='engagement_rate', data=df, alpha=0.5)
    plt.title("Engagement vs Days Since Upload")
    plt.tight_layout()
    plt.show()

