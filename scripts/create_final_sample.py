"""
Create a representative 250-customer sample for the SmartRetention CRM UI.

The script reads the validated UI-ready dataset, keeps all columns, and writes
a smaller CSV plus an Excel summary file for prototype usage.
"""

from pathlib import Path

import pandas as pd


RANDOM_STATE = 42
TARGET_TOTAL_ROWS = 250

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_dataset_prototype_ui_ready.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "final"
OUTPUT_CSV_PATH = OUTPUT_DIR / "smartretention_sample_250.csv"
OUTPUT_EXCEL_PATH = OUTPUT_DIR / "sample_250_summary.xlsx"

REQUIRED_COLUMNS = [
    "Customer_ID",
    "client_name",
    "risk_level",
    "prediction_churn",
    "commentaire_type",
    "cause_principale",
    "action_recommandee",
    "priorite_action",
    "churn_score_percent",
]

BASE_RISK_QUOTAS = {
    "Élevé": 100,
    "Moyen": 50,
    "Faible": 100,
}

COMMENT_TYPES = [
    "Sans commentaire",
    "Négatif",
    "Neutre",
    "Positif",
]

IMPORTANT_CAUSES = [
    "Sans commentaire",
    "Support client",
    "Prix",
    "Abandon panier / frais",
    "Qualité produit",
    "Manque d’engagement",
    "Satisfaction",
    "Expérience générale",
    "Insatisfaction générale",
]


def check_required_columns(dataframe: pd.DataFrame) -> None:
    """Stop with a clear error if the input file does not contain expected columns."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in dataframe.columns]

    if missing_columns:
        missing_text = ", ".join(missing_columns)
        raise ValueError(f"Missing required columns in input file: {missing_text}")


def build_risk_quotas(dataframe: pd.DataFrame) -> dict[str, int]:
    """Build final risk quotas, with a fallback if there are too few Moyen clients."""
    quotas = BASE_RISK_QUOTAS.copy()
    available_moyen = int((dataframe["risk_level"] == "Moyen").sum())

    if available_moyen < quotas["Moyen"]:
        missing_moyen = quotas["Moyen"] - available_moyen
        quotas["Moyen"] = available_moyen
        quotas["Élevé"] += missing_moyen // 2 + missing_moyen % 2
        quotas["Faible"] += missing_moyen // 2

    return quotas


def sort_candidates(dataframe: pd.DataFrame, risk_level: str | None = None) -> pd.DataFrame:
    """Order candidates in a useful way for the prototype."""
    if risk_level == "Élevé":
        return dataframe.sort_values("churn_score_percent", ascending=False)

    if risk_level == "Moyen":
        return dataframe.sample(frac=1, random_state=RANDOM_STATE)

    if risk_level == "Faible":
        comment_priority = {
            "Positif": 0,
            "Neutre": 1,
            "Sans commentaire": 2,
            "Négatif": 3,
        }
        ordered = dataframe.copy()
        ordered["_comment_priority"] = ordered["commentaire_type"].map(comment_priority).fillna(9)
        return ordered.sort_values(["_comment_priority", "churn_score_percent"], ascending=[True, False]).drop(
            columns="_comment_priority"
        )

    return dataframe.sample(frac=1, random_state=RANDOM_STATE)


def add_rows(
    selected_parts: list[pd.DataFrame],
    selected_ids: set,
    candidates: pd.DataFrame,
    number_to_take: int,
) -> int:
    """Append rows that are not already selected and return how many were added."""
    if number_to_take <= 0 or candidates.empty:
        return 0

    unique_candidates = candidates[~candidates["Customer_ID"].isin(selected_ids)]
    rows_to_add = unique_candidates.head(number_to_take)

    if rows_to_add.empty:
        return 0

    selected_parts.append(rows_to_add)
    selected_ids.update(rows_to_add["Customer_ID"])
    return len(rows_to_add)


def current_risk_counts(selected_parts: list[pd.DataFrame]) -> pd.Series:
    """Return current selected row counts by risk level."""
    if not selected_parts:
        return pd.Series(dtype=int)

    selected = pd.concat(selected_parts, ignore_index=True)
    return selected["risk_level"].value_counts()


def add_cause_examples(
    dataframe: pd.DataFrame,
    selected_parts: list[pd.DataFrame],
    selected_ids: set,
    risk_quotas: dict[str, int],
) -> None:
    """Try to include at least 3 rows for each important cause when possible."""
    for cause in IMPORTANT_CAUSES:
        cause_candidates = dataframe[dataframe["cause_principale"] == cause]

        if cause_candidates.empty:
            continue

        target_for_cause = min(3, len(cause_candidates))
        already_selected = 0

        while already_selected < target_for_cause:
            risk_counts = current_risk_counts(selected_parts)
            added_one_row = False

            for risk_level in ["Élevé", "Moyen", "Faible"]:
                if int(risk_counts.get(risk_level, 0)) >= risk_quotas[risk_level]:
                    continue

                candidates = cause_candidates[cause_candidates["risk_level"] == risk_level]
                candidates = sort_candidates(candidates, risk_level)
                added = add_rows(selected_parts, selected_ids, candidates, 1)

                if added:
                    already_selected += added
                    added_one_row = True
                    break

            if not added_one_row:
                break


def calculate_comment_type_targets(candidates: pd.DataFrame, rows_needed: int) -> dict[str, int]:
    """Calculate small stratified targets by commentaire_type."""
    available_counts = candidates["commentaire_type"].value_counts()
    available_types = [comment_type for comment_type in COMMENT_TYPES if comment_type in available_counts.index]

    if rows_needed <= 0 or not available_types:
        return {}

    targets = {}
    total_available = int(available_counts.sum())

    for comment_type in available_types:
        proportional_count = int(rows_needed * available_counts[comment_type] / total_available)
        targets[comment_type] = proportional_count

    if rows_needed >= len(available_types):
        for comment_type in available_types:
            targets[comment_type] = max(1, targets[comment_type])

    while sum(targets.values()) > rows_needed:
        largest_type = max(targets, key=targets.get)
        targets[largest_type] -= 1

    while sum(targets.values()) < rows_needed:
        best_type = max(available_types, key=lambda value: available_counts[value] - targets.get(value, 0))
        targets[best_type] = targets.get(best_type, 0) + 1

    return targets


def fill_risk_quota(
    dataframe: pd.DataFrame,
    selected_parts: list[pd.DataFrame],
    selected_ids: set,
    risk_level: str,
    risk_quota: int,
) -> None:
    """Fill one risk-level quota while preserving commentaire_type diversity."""
    current_count = int(current_risk_counts(selected_parts).get(risk_level, 0))
    rows_needed = risk_quota - current_count

    if rows_needed <= 0:
        return

    risk_candidates = dataframe[
        (dataframe["risk_level"] == risk_level) & (~dataframe["Customer_ID"].isin(selected_ids))
    ]
    comment_type_targets = calculate_comment_type_targets(risk_candidates, rows_needed)

    for comment_type, comment_type_target in comment_type_targets.items():
        candidates = risk_candidates[risk_candidates["commentaire_type"] == comment_type]
        candidates = sort_candidates(candidates, risk_level)
        add_rows(selected_parts, selected_ids, candidates, comment_type_target)

    current_count = int(current_risk_counts(selected_parts).get(risk_level, 0))
    rows_needed = risk_quota - current_count

    if rows_needed > 0:
        remaining_candidates = dataframe[
            (dataframe["risk_level"] == risk_level) & (~dataframe["Customer_ID"].isin(selected_ids))
        ]
        remaining_candidates = sort_candidates(remaining_candidates, risk_level)
        add_rows(selected_parts, selected_ids, remaining_candidates, rows_needed)


def complete_total_if_needed(
    dataframe: pd.DataFrame,
    selected_parts: list[pd.DataFrame],
    selected_ids: set,
) -> None:
    """Final safety net to reach exactly 250 rows if any category was short."""
    selected_count = sum(len(part) for part in selected_parts)
    rows_needed = TARGET_TOTAL_ROWS - selected_count

    if rows_needed <= 0:
        return

    remaining_candidates = dataframe[~dataframe["Customer_ID"].isin(selected_ids)]
    remaining_candidates = remaining_candidates.sort_values("churn_score_percent", ascending=False)
    add_rows(selected_parts, selected_ids, remaining_candidates, rows_needed)


def create_summary_table(series: pd.Series) -> pd.DataFrame:
    """Convert a value count into a simple two-column summary table."""
    summary = series.value_counts(dropna=False).reset_index()
    summary.columns = ["value", "count"]
    return summary


def print_summary(sample: pd.DataFrame) -> None:
    """Print the requested terminal summary."""
    print("Final 250-customer sample created successfully.")
    print(f"Output CSV: {OUTPUT_CSV_PATH}")
    print(f"Output Excel summary: {OUTPUT_EXCEL_PATH}")
    print(f"\nTotal rows: {len(sample)}")

    for title, column_name in [
        ("risk_level distribution", "risk_level"),
        ("prediction_churn distribution", "prediction_churn"),
        ("commentaire_type distribution", "commentaire_type"),
        ("cause_principale distribution", "cause_principale"),
        ("priorite_action distribution", "priorite_action"),
    ]:
        print(f"\n{title}:")
        print(sample[column_name].value_counts(dropna=False).to_string())

    top_10_columns = [
        "Customer_ID",
        "client_name",
        "churn_score_percent",
        "risk_level",
        "commentaire_type",
        "cause_principale",
        "action_recommandee",
    ]
    print("\nTop 10 highest-risk clients in the sample:")
    print(sample.sort_values("churn_score_percent", ascending=False).head(10)[top_10_columns].to_string(index=False))


def save_excel_summary(sample: pd.DataFrame) -> None:
    """Save summary tables to separate Excel sheets."""
    top_10_columns = [
        "Customer_ID",
        "client_name",
        "churn_score_percent",
        "risk_level",
        "commentaire_type",
        "cause_principale",
        "action_recommandee",
    ]
    top_10 = sample.sort_values("churn_score_percent", ascending=False).head(10)[top_10_columns]

    with pd.ExcelWriter(OUTPUT_EXCEL_PATH) as writer:
        create_summary_table(sample["risk_level"]).to_excel(
            writer, sheet_name="risk_level_distribution", index=False
        )
        create_summary_table(sample["commentaire_type"]).to_excel(
            writer, sheet_name="commentaire_type_distribution", index=False
        )
        create_summary_table(sample["cause_principale"]).to_excel(
            writer, sheet_name="cause_principale_distribution", index=False
        )
        create_summary_table(sample["priorite_action"]).to_excel(
            writer, sheet_name="priorite_action_distribution", index=False
        )
        top_10.to_excel(writer, sheet_name="top_10_highest_risk", index=False)


def main() -> None:
    dataframe = pd.read_csv(INPUT_PATH)
    check_required_columns(dataframe)

    risk_quotas = build_risk_quotas(dataframe)
    selected_parts = []
    selected_ids = set()

    add_cause_examples(dataframe, selected_parts, selected_ids, risk_quotas)

    for risk_level, risk_quota in risk_quotas.items():
        fill_risk_quota(dataframe, selected_parts, selected_ids, risk_level, risk_quota)

    complete_total_if_needed(dataframe, selected_parts, selected_ids)

    sample = pd.concat(selected_parts, ignore_index=True)
    sample = sample.drop_duplicates(subset="Customer_ID").head(TARGET_TOTAL_ROWS)

    if len(sample) != TARGET_TOTAL_ROWS:
        raise ValueError(f"Expected {TARGET_TOTAL_ROWS} rows, but got {len(sample)} rows.")

    if sample["Customer_ID"].duplicated().any():
        raise ValueError("Duplicate Customer_ID values found in the final sample.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sample.to_csv(OUTPUT_CSV_PATH, index=False)
    save_excel_summary(sample)
    print_summary(sample)


if __name__ == "__main__":
    main()
