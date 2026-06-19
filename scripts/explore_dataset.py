from pathlib import Path
import os

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_dataset_unified.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
SUMMARY_PATH = REPORTS_DIR / "data_exploration_summary.csv"
MATPLOTLIB_CONFIG_DIR = REPORTS_DIR / ".matplotlib"

# Keep matplotlib cache files inside the project to avoid permission issues.
MATPLOTLIB_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MATPLOTLIB_CONFIG_DIR))

import matplotlib.pyplot as plt

CHURN_COLUMN = "churned"
COMMENT_COLUMN = "commentaire_client"
COMMENT_TYPE_COLUMN = "commentaire_type"

METRICS_BY_CHURN = [
    "satisfaction_score",
    "engagement_score",
    "days_since_last_purchase",
    "customer_support_tickets",
    "cart_abandonment_rate",
    "return_rate",
]


def load_dataset() -> pd.DataFrame:
    """Load the unified SmartRetention dataset."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    return pd.read_csv(DATA_PATH)


def create_report_folders() -> None:
    """Create report folders if they do not already exist."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def print_basic_information(df: pd.DataFrame) -> None:
    """Print useful high-level information about the dataset."""
    row_count, column_count = df.shape

    print("Basic dataset information")
    print(f"Rows: {row_count}")
    print(f"Columns: {column_count}")

    print("\nColumn names:")
    for column in df.columns:
        print(f"- {column}")

    print("\nMissing values per column:")
    print(df.isna().sum())

    if CHURN_COLUMN in df.columns:
        churn_distribution = df[CHURN_COLUMN].value_counts(dropna=False)
        churn_rate = (df[CHURN_COLUMN] == "Yes").mean() * 100

        print("\nChurned distribution:")
        print(churn_distribution)
        print(f"\nChurn rate: {churn_rate:.2f}%")
    else:
        print(f"\nColumn '{CHURN_COLUMN}' not found.")

    if COMMENT_COLUMN in df.columns:
        clients_with_comments = df[COMMENT_COLUMN].fillna("").ne("").sum()
        comment_percentage = clients_with_comments / row_count * 100 if row_count else 0

        print(
            "\nClients with comments: "
            f"{clients_with_comments} ({comment_percentage:.2f}%)"
        )
    else:
        print(f"\nColumn '{COMMENT_COLUMN}' not found.")

    if COMMENT_TYPE_COLUMN in df.columns:
        comment_type_distribution = (
            df[COMMENT_TYPE_COLUMN]
            .fillna("")
            .replace("", "Sans commentaire")
            .value_counts(dropna=False)
        )

        print("\nCommentaire_type distribution:")
        print(comment_type_distribution)
    else:
        print(f"\nColumn '{COMMENT_TYPE_COLUMN}' not found.")


def compute_summary_by_churn(df: pd.DataFrame) -> pd.DataFrame:
    """Compute mean values of important variables by churn status."""
    missing_columns = [
        column for column in [CHURN_COLUMN, *METRICS_BY_CHURN] if column not in df.columns
    ]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    summary = df.groupby(CHURN_COLUMN)[METRICS_BY_CHURN].mean().round(3)

    print("\nMean statistics by churned:")
    print(summary.to_string())

    return summary


def save_bar_chart(
    values: pd.Series,
    title: str,
    x_label: str,
    y_label: str,
    output_path: Path,
    color: str = "#4C78A8",
) -> None:
    """Save a simple bar chart using matplotlib."""
    plt.figure(figsize=(8, 5))
    values.plot(kind="bar", color=color)
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def create_figures(df: pd.DataFrame) -> None:
    """Create and save all requested exploratory figures."""
    churn_distribution = df[CHURN_COLUMN].value_counts()
    save_bar_chart(
        churn_distribution,
        "Churn Distribution",
        "Churned",
        "Number of clients",
        FIGURES_DIR / "churn_distribution.png",
    )

    comment_type_distribution = (
        df[COMMENT_TYPE_COLUMN]
        .fillna("")
        .replace("", "Sans commentaire")
        .value_counts()
    )
    save_bar_chart(
        comment_type_distribution,
        "Commentaire Type Distribution",
        "Commentaire type",
        "Number of clients",
        FIGURES_DIR / "commentaire_type_distribution.png",
        color="#72B7B2",
    )

    figure_settings = {
        "satisfaction_score": (
            "Mean Satisfaction Score by Churn",
            "Mean satisfaction score",
            "satisfaction_by_churn.png",
        ),
        "engagement_score": (
            "Mean Engagement Score by Churn",
            "Mean engagement score",
            "engagement_by_churn.png",
        ),
        "days_since_last_purchase": (
            "Mean Days Since Last Purchase by Churn",
            "Mean days since last purchase",
            "days_since_last_purchase_by_churn.png",
        ),
        "customer_support_tickets": (
            "Mean Support Tickets by Churn",
            "Mean support tickets",
            "support_tickets_by_churn.png",
        ),
        "cart_abandonment_rate": (
            "Mean Cart Abandonment Rate by Churn",
            "Mean cart abandonment rate",
            "cart_abandonment_by_churn.png",
        ),
        "return_rate": (
            "Mean Return Rate by Churn",
            "Mean return rate",
            "return_rate_by_churn.png",
        ),
    }

    for column, (title, y_label, file_name) in figure_settings.items():
        values_by_churn = df.groupby(CHURN_COLUMN)[column].mean()
        save_bar_chart(
            values_by_churn,
            title,
            "Churned",
            y_label,
            FIGURES_DIR / file_name,
            color="#F58518",
        )


def main() -> None:
    """Run the exploratory data analysis step."""
    create_report_folders()

    df = load_dataset()
    print_basic_information(df)

    summary = compute_summary_by_churn(df)
    summary.to_csv(SUMMARY_PATH)
    print(f"\nSummary statistics saved to: {SUMMARY_PATH}")

    create_figures(df)
    print(f"Figures saved to: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
