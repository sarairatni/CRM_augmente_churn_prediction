from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_dataset_unified.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_model_ready.csv"

TARGET_COLUMN = "churned"
BINARY_COLUMNS = ["loyalty_member", TARGET_COLUMN]

FEATURE_COLUMNS = [
    "account_age_months",
    "avg_order_value",
    "total_orders",
    "days_since_last_purchase",
    "discount_usage_rate",
    "return_rate",
    "customer_support_tickets",
    "loyalty_member",
    "browsing_frequency_per_week",
    "cart_abandonment_rate",
    "product_review_score_avg",
    "engagement_score",
    "satisfaction_score",
    "price_sensitivity_index",
]

REQUIRED_COLUMNS = FEATURE_COLUMNS + [TARGET_COLUMN]
MODEL_COLUMNS = FEATURE_COLUMNS + [TARGET_COLUMN]

EXCLUDED_COLUMNS = [
    "Customer_ID",
    "client_name",
    "commentaire_client",
    "commentaire_type",
]


def load_dataset() -> pd.DataFrame:
    """Load the unified dataset."""
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT_PATH}")

    return pd.read_csv(INPUT_PATH)


def check_required_columns(df: pd.DataFrame) -> None:
    """Stop the script if a required column is missing."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")


def encode_yes_no_column(df: pd.DataFrame, column: str) -> None:
    """Encode a Yes/No column as 1/0."""
    df[column] = df[column].map({"Yes": 1, "No": 0})

    if df[column].isna().any():
        raise ValueError(
            f"Column '{column}' contains values other than 'Yes' or 'No'. "
            "Please check the source dataset."
        )

    df[column] = df[column].astype(int)


def clean_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Convert model columns to numeric values and fill missing values with medians."""
    df = df.copy()

    for column in MODEL_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

        median_value = df[column].median()
        df[column] = df[column].fillna(median_value)

    return df


def prepare_model_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Create a clean model-ready dataset with only features and target."""
    check_required_columns(df)

    model_df = df[MODEL_COLUMNS].copy()

    for column in BINARY_COLUMNS:
        encode_yes_no_column(model_df, column)

    model_df = clean_numeric_columns(model_df)

    return model_df


def print_summary(model_df: pd.DataFrame) -> None:
    """Print a short summary of the cleaned model-ready dataset."""
    row_count, column_count = model_df.shape

    print("Model-ready dataset summary")
    print(f"Rows: {row_count}")
    print(f"Columns: {column_count}")

    print("\nColumn names:")
    for column in model_df.columns:
        print(f"- {column}")

    print("\nMissing values after cleaning:")
    print(model_df.isna().sum())

    print("\nChurned distribution after encoding:")
    print(model_df[TARGET_COLUMN].value_counts(dropna=False).sort_index())

    print("\nLoyalty_member distribution after encoding:")
    print(model_df["loyalty_member"].value_counts(dropna=False).sort_index())


def main() -> None:
    """Prepare the model-ready SmartRetention dataset without training a model."""
    unified_df = load_dataset()
    model_df = prepare_model_dataset(unified_df)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    model_df.to_csv(OUTPUT_PATH, index=False)

    print_summary(model_df)
    print(f"\nModel-ready dataset saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
