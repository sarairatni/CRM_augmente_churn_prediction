from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "best_churn_model.pkl"
FEATURES_PATH = PROJECT_ROOT / "models" / "model_features.json"
MODEL_READY_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_model_ready.csv"
UNIFIED_DATASET_PATH = (
    PROJECT_ROOT / "data" / "processed" / "smartretention_dataset_unified.csv"
)
OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "smartretention_dataset_with_churn_scores.csv"
)


def load_model():
    """Load the trained churn model."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}. "
            "Run scripts/train_churn_model.py first."
        )

    return joblib.load(MODEL_PATH)


def load_feature_list() -> list[str]:
    """Load the feature names used during model training."""
    if not FEATURES_PATH.exists():
        raise FileNotFoundError(
            f"Feature list not found: {FEATURES_PATH}. "
            "Run scripts/train_churn_model.py first."
        )

    with FEATURES_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_csv(path: Path, description: str) -> pd.DataFrame:
    """Load a CSV file with a clear error if it does not exist."""
    if not path.exists():
        raise FileNotFoundError(f"{description} not found: {path}")

    return pd.read_csv(path)


def check_required_features(df: pd.DataFrame, feature_columns: list[str]) -> None:
    """Check that every model feature exists in the model-ready dataset."""
    missing_features = [
        column for column in feature_columns if column not in df.columns
    ]

    if missing_features:
        raise ValueError(f"Missing model features: {missing_features}")


def predict_churn_scores(model, X: pd.DataFrame) -> np.ndarray:
    """Predict churn probabilities for class 1."""
    if not hasattr(model, "predict_proba"):
        raise TypeError(
            "The loaded model does not support predict_proba. "
            "Churn probabilities are required for the CRM prototype."
        )

    probabilities = model.predict_proba(X)

    if probabilities.shape[1] < 2:
        raise ValueError(
            "The model did not return probabilities for both classes. "
            "Cannot calculate probability of churn class 1."
        )

    return probabilities[:, 1]


def create_risk_level(churn_score: pd.Series) -> pd.Series:
    """Convert churn scores into business-friendly risk levels."""
    conditions = [
        churn_score < 0.40,
        (churn_score >= 0.40) & (churn_score < 0.70),
        churn_score >= 0.70,
    ]
    choices = ["Faible", "Moyen", "Élevé"]

    return pd.Series(
        np.select(conditions, choices, default="Moyen"),
        index=churn_score.index,
    )


def create_prediction_label(risk_level: pd.Series) -> pd.Series:
    """Convert risk levels into CRM action labels."""
    prediction_mapping = {
        "Faible": "Stable",
        "Moyen": "À surveiller",
        "Élevé": "À risque",
    }

    return risk_level.map(prediction_mapping)


def print_summary(enriched_df: pd.DataFrame) -> None:
    """Print useful information about the generated churn scores."""
    print("Churn score generation summary")
    print(f"Rows: {len(enriched_df)}")
    print(f"Average churn_score: {enriched_df['churn_score'].mean():.4f}")

    print("\nRisk level distribution:")
    print(enriched_df["risk_level"].value_counts(dropna=False))

    print("\nPrediction churn distribution:")
    print(enriched_df["prediction_churn"].value_counts(dropna=False))

    display_columns = [
        "Customer_ID",
        "client_name",
        "churn_score_percent",
        "risk_level",
        "prediction_churn",
    ]
    missing_display_columns = [
        column for column in display_columns if column not in enriched_df.columns
    ]
    if missing_display_columns:
        raise ValueError(
            "Cannot display top risk clients because these columns are missing: "
            f"{missing_display_columns}"
        )

    top_risk_clients = (
        enriched_df.sort_values("churn_score", ascending=False)
        .head(10)[display_columns]
    )

    print("\nTop 10 highest-risk clients:")
    print(top_risk_clients.to_string(index=False))


def main() -> None:
    """Generate churn scores and add them to the complete unified dataset."""
    model = load_model()
    feature_columns = load_feature_list()

    model_ready_df = load_csv(MODEL_READY_PATH, "Model-ready dataset")
    check_required_features(model_ready_df, feature_columns)
    X = model_ready_df[feature_columns]

    churn_scores = predict_churn_scores(model, X)

    unified_df = load_csv(UNIFIED_DATASET_PATH, "Unified dataset")
    if len(unified_df) != len(model_ready_df):
        raise ValueError(
            "The unified dataset and model-ready dataset do not have the same "
            f"number of rows. Unified: {len(unified_df)}, "
            f"model-ready: {len(model_ready_df)}."
        )

    enriched_df = unified_df.copy()
    enriched_df["churn_score"] = churn_scores
    enriched_df["churn_score_percent"] = (enriched_df["churn_score"] * 100).round(2)
    enriched_df["risk_level"] = create_risk_level(enriched_df["churn_score"])
    enriched_df["prediction_churn"] = create_prediction_label(enriched_df["risk_level"])

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    enriched_df.to_csv(OUTPUT_PATH, index=False)

    print_summary(enriched_df)
    print(f"\nDataset with churn scores saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
