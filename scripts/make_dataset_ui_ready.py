"""
Prepare the SmartRetention prototype dataset for easier UI usage.

This script keeps the validated dataset unchanged and creates a new CSV where
missing comment-related fields are replaced with explicit labels.
"""

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_dataset_prototype.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_dataset_prototype_ui_ready.csv"

FIELDS_TO_FILL = {
    "commentaire_client": "Aucun commentaire disponible",
    "commentaire_type": "Sans commentaire",
    "cause_principale": "Sans commentaire",
}

PROTECTED_COLUMNS = [
    "churn_score",
    "churn_score_percent",
    "risk_level",
    "prediction_churn",
    "action_recommandee",
    "resume_ia",
]


def is_empty_value(value) -> bool:
    """Return True when a CSV cell is empty, null, or only spaces."""
    if pd.isna(value):
        return True
    return str(value).strip() == ""


def fill_empty_values(dataframe: pd.DataFrame, column_name: str, replacement: str) -> None:
    """Replace only empty values in one column, keeping existing text untouched."""
    dataframe[column_name] = dataframe[column_name].apply(
        lambda value: replacement if is_empty_value(value) else value
    )


def check_required_columns(dataframe: pd.DataFrame) -> None:
    """Stop with a clear message if an expected column is missing."""
    required_columns = list(FIELDS_TO_FILL) + PROTECTED_COLUMNS
    missing_columns = [column for column in required_columns if column not in dataframe.columns]

    if missing_columns:
        missing_text = ", ".join(missing_columns)
        raise ValueError(f"Colonnes manquantes dans le fichier source : {missing_text}")


def assert_protected_columns_unchanged(
    original_dataframe: pd.DataFrame, ui_dataframe: pd.DataFrame
) -> None:
    """Make sure model outputs, actions, and AI summaries were not modified."""
    for column_name in PROTECTED_COLUMNS:
        original_values = original_dataframe[column_name].fillna("__EMPTY__").astype(str)
        ui_values = ui_dataframe[column_name].fillna("__EMPTY__").astype(str)

        if not original_values.equals(ui_values):
            raise ValueError(f"La colonne protegee a ete modifiee : {column_name}")


def print_distribution(title: str, series: pd.Series) -> None:
    """Print a simple value count table."""
    print(f"\n{title}")
    print(series.value_counts(dropna=False).to_string())


def main() -> None:
    dataframe = pd.read_csv(INPUT_PATH)
    check_required_columns(dataframe)

    ui_dataframe = dataframe.copy()

    for column_name, replacement in FIELDS_TO_FILL.items():
        fill_empty_values(ui_dataframe, column_name, replacement)

    assert_protected_columns_unchanged(dataframe, ui_dataframe)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    ui_dataframe.to_csv(OUTPUT_PATH, index=False)

    empty_counts = {
        column_name: int(ui_dataframe[column_name].apply(is_empty_value).sum())
        for column_name in FIELDS_TO_FILL
    }

    print("Dataset UI-ready genere avec succes.")
    print(f"Fichier source : {INPUT_PATH}")
    print(f"Fichier de sortie : {OUTPUT_PATH}")
    print(f"\nNombre total de lignes : {len(ui_dataframe)}")
    print(
        "Lignes avec commentaire_client = "
        f"\"Aucun commentaire disponible\" : "
        f"{(ui_dataframe['commentaire_client'] == 'Aucun commentaire disponible').sum()}"
    )

    print_distribution(
        "Distribution de commentaire_type :",
        ui_dataframe["commentaire_type"],
    )
    print_distribution(
        "Distribution de cause_principale :",
        ui_dataframe["cause_principale"],
    )

    print("\nValeurs vides restantes :")
    for column_name, empty_count in empty_counts.items():
        print(f"- {column_name} : {empty_count}")

    if all(empty_count == 0 for empty_count in empty_counts.values()):
        print("\nVerification OK : plus aucune valeur vide dans les colonnes ciblees.")
    else:
        raise ValueError("Des valeurs vides restent dans les colonnes ciblees.")


if __name__ == "__main__":
    main()
