from pathlib import Path
import json
import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_model_ready.csv"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
MODEL_PATH = MODELS_DIR / "best_churn_model.pkl"
FEATURES_PATH = MODELS_DIR / "model_features.json"
EVALUATION_REPORT_PATH = REPORTS_DIR / "model_evaluation.txt"
MATPLOTLIB_CONFIG_DIR = REPORTS_DIR / ".matplotlib"

# Keep matplotlib cache files inside the project to avoid permission issues.
MATPLOTLIB_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MATPLOTLIB_CONFIG_DIR))

import matplotlib.pyplot as plt

TARGET_COLUMN = "churned"
RANDOM_STATE = 42


def create_output_folders() -> None:
    """Create all output folders needed by the training script."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def load_model_ready_dataset() -> pd.DataFrame:
    """Load the model-ready dataset."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Model-ready dataset not found: {DATA_PATH}")

    return pd.read_csv(DATA_PATH)


def check_target_column(df: pd.DataFrame) -> None:
    """Check that the churn target column exists."""
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"Required target column '{TARGET_COLUMN}' was not found.")


def save_feature_list(feature_columns: list[str]) -> None:
    """Save the model feature names in a JSON file."""
    with FEATURES_PATH.open("w", encoding="utf-8") as file:
        json.dump(feature_columns, file, indent=4, ensure_ascii=False)


def train_models(X_train: pd.DataFrame, y_train: pd.Series) -> dict:
    """Train Logistic Regression and Random Forest models."""
    logistic_regression = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "model",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )

    random_forest = RandomForestClassifier(
        n_estimators=300,
        random_state=RANDOM_STATE,
        class_weight="balanced",
        max_depth=None,
        n_jobs=-1,
    )

    models = {
        "Logistic Regression": logistic_regression,
        "Random Forest": random_forest,
    }

    for model in models.values():
        model.fit(X_train, y_train)

    return models


def evaluate_model(model, X_test: pd.DataFrame, y_test: pd.Series) -> dict:
    """Evaluate one model on the test set."""
    y_pred = model.predict(X_test)

    return {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision_class_1": precision_score(y_test, y_pred, pos_label=1, zero_division=0),
        "recall_class_1": recall_score(y_test, y_pred, pos_label=1, zero_division=0),
        "f1_class_1": f1_score(y_test, y_pred, pos_label=1, zero_division=0),
        "classification_report": classification_report(y_test, y_pred, zero_division=0),
        "confusion_matrix": confusion_matrix(y_test, y_pred),
    }


def save_confusion_matrix_figure(matrix, title: str, output_path: Path) -> None:
    """Save a confusion matrix figure using matplotlib only."""
    plt.figure(figsize=(6, 5))
    plt.imshow(matrix, interpolation="nearest", cmap="Blues")
    plt.title(title)
    plt.colorbar()

    class_labels = ["Stable (0)", "Churn (1)"]
    plt.xticks([0, 1], class_labels)
    plt.yticks([0, 1], class_labels)
    plt.xlabel("Predicted label")
    plt.ylabel("True label")

    for row_index in range(matrix.shape[0]):
        for column_index in range(matrix.shape[1]):
            value = matrix[row_index, column_index]
            plt.text(
                column_index,
                row_index,
                str(value),
                ha="center",
                va="center",
                color="white" if value > matrix.max() / 2 else "black",
            )

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def save_feature_importance_figure(
    model: RandomForestClassifier,
    feature_columns: list[str],
) -> None:
    """Save the top 15 Random Forest feature importances."""
    importances = pd.Series(model.feature_importances_, index=feature_columns)
    top_importances = importances.sort_values(ascending=False).head(15).sort_values()

    plt.figure(figsize=(9, 6))
    top_importances.plot(kind="barh", color="#4C78A8")
    plt.title("Top 15 Random Forest Feature Importances")
    plt.xlabel("Importance")
    plt.ylabel("Feature")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "random_forest_feature_importance.png", dpi=150)
    plt.close()


def select_best_model(evaluations: dict, models: dict) -> tuple[str, object, str]:
    """Select the best model using F1-score, then recall for class 1."""
    logistic_metrics = evaluations["Logistic Regression"]
    forest_metrics = evaluations["Random Forest"]

    f1_difference = abs(
        logistic_metrics["f1_class_1"] - forest_metrics["f1_class_1"]
    )

    if f1_difference <= 0.01:
        metric_used = "F1-scores were very close, so recall for class 1 was used."
        best_name = max(
            evaluations,
            key=lambda name: evaluations[name]["recall_class_1"],
        )
    else:
        metric_used = "The highest F1-score for class 1 was used."
        best_name = max(
            evaluations,
            key=lambda name: evaluations[name]["f1_class_1"],
        )

    explanation = (
        f"Selected model: {best_name}. {metric_used} "
        "In this CRM churn project, class 1 recall and F1-score are prioritized "
        "because missing churn-risk customers is costly."
    )

    return best_name, models[best_name], explanation


def format_distribution(series: pd.Series) -> str:
    """Format a class distribution for the text report."""
    counts = series.value_counts().sort_index()
    percentages = series.value_counts(normalize=True).sort_index() * 100

    lines = []
    for class_value in counts.index:
        lines.append(
            f"- {class_value}: {counts[class_value]} ({percentages[class_value]:.2f}%)"
        )
    return "\n".join(lines)


def build_evaluation_report(
    df: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    evaluations: dict,
    selection_explanation: str,
) -> str:
    """Build a clear text report for model evaluation."""
    report_lines = [
        "SmartRetention CRM - Churn Model Evaluation",
        "=" * 48,
        "",
        f"Dataset size: {len(df)} rows, {len(df.columns)} columns",
        f"Train size: {len(y_train)} rows",
        f"Test size: {len(y_test)} rows",
        "",
        "Churn distribution in full dataset:",
        format_distribution(df[TARGET_COLUMN]),
        "",
        "Churn distribution in train set:",
        format_distribution(y_train),
        "",
        "Churn distribution in test set:",
        format_distribution(y_test),
        "",
    ]

    for model_name, metrics in evaluations.items():
        matrix = metrics["confusion_matrix"]
        report_lines.extend(
            [
                f"{model_name}",
                "-" * len(model_name),
                f"Accuracy: {metrics['accuracy']:.4f}",
                f"Precision for class 1: {metrics['precision_class_1']:.4f}",
                f"Recall for class 1: {metrics['recall_class_1']:.4f}",
                f"F1-score for class 1: {metrics['f1_class_1']:.4f}",
                "",
                "Classification report:",
                metrics["classification_report"],
                "Confusion matrix:",
                str(matrix),
                "",
            ]
        )

    report_lines.extend(
        [
            "Model selection",
            "---------------",
            selection_explanation,
            "",
        ]
    )

    return "\n".join(report_lines)


def main() -> None:
    """Train churn models, evaluate them, and save the best one."""
    create_output_folders()

    df = load_model_ready_dataset()
    check_target_column(df)

    X = df.drop(columns=[TARGET_COLUMN])
    y = df[TARGET_COLUMN]
    feature_columns = list(X.columns)
    save_feature_list(feature_columns)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    models = train_models(X_train, y_train)
    evaluations = {
        name: evaluate_model(model, X_test, y_test)
        for name, model in models.items()
    }

    save_confusion_matrix_figure(
        evaluations["Logistic Regression"]["confusion_matrix"],
        "Confusion Matrix - Logistic Regression",
        FIGURES_DIR / "confusion_matrix_logistic_regression.png",
    )
    save_confusion_matrix_figure(
        evaluations["Random Forest"]["confusion_matrix"],
        "Confusion Matrix - Random Forest",
        FIGURES_DIR / "confusion_matrix_random_forest.png",
    )
    save_feature_importance_figure(models["Random Forest"], feature_columns)

    best_name, best_model, selection_explanation = select_best_model(evaluations, models)
    joblib.dump(best_model, MODEL_PATH)

    report = build_evaluation_report(
        df,
        y_train,
        y_test,
        evaluations,
        selection_explanation,
    )
    EVALUATION_REPORT_PATH.write_text(report, encoding="utf-8")

    print("Training completed.")
    print(f"Selected model: {best_name}")
    print(f"Best model saved to: {MODEL_PATH}")
    print(f"Feature list saved to: {FEATURES_PATH}")
    print(f"Evaluation report saved to: {EVALUATION_REPORT_PATH}")
    print(f"Figures saved to: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
