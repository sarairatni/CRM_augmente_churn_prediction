from pathlib import Path
import os
import unicodedata

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "smartretention_dataset_with_churn_scores.csv"
)
OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "smartretention_dataset_prototype.csv"
)
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
NLP_SUMMARY_PATH = REPORTS_DIR / "nlp_comment_analysis_summary.csv"
ACTION_SUMMARY_PATH = REPORTS_DIR / "action_recommendation_summary.csv"
MATPLOTLIB_CONFIG_DIR = REPORTS_DIR / ".matplotlib"

# Keep matplotlib cache files inside the project to avoid permission issues.
MATPLOTLIB_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MATPLOTLIB_CONFIG_DIR))

import matplotlib.pyplot as plt


REQUIRED_COLUMNS = [
    "Customer_ID",
    "client_name",
    "commentaire_client",
    "commentaire_type",
    "churn_score",
    "churn_score_percent",
    "risk_level",
    "prediction_churn",
]

CAUSE_KEYWORDS = {
    "Support client": [
        "support",
        "service client",
        "demande",
        "demandes",
        "réponse",
        "réponses",
        "répondre",
        "contacter",
        "problème",
        "problèmes",
        "résolution",
    ],
    "Qualité produit": [
        "qualité",
        "produit",
        "produits",
        "article",
        "articles",
        "retour",
        "retours",
        "retourner",
        "déçu",
        "déception",
        "attentes",
    ],
    "Prix": [
        "prix",
        "cher",
        "chère",
        "chers",
        "chères",
        "promotion",
        "promotions",
        "réduction",
        "réductions",
        "attractives",
        "trop élevés",
        "moins cher",
    ],
    "Abandon panier / frais": [
        "panier",
        "paiement",
        "frais",
        "livraison",
        "frais supplémentaires",
        "finaliser",
        "checkout",
    ],
    "Manque d’engagement": [
        "consulte parfois",
        "je ne commande pas toujours",
        "pas toujours assez ciblées",
        "manque parfois de personnalisation",
        "sans vraie différence",
        "offres adaptées",
        "recommandations",
        "valeur",
        "besoins",
        "consulte moins",
        "intérêt",
        "adaptée",
        "adaptées",
        "recherche",
        "trouve plus",
    ],
    "Satisfaction": [
        "satisfaite",
        "satisfait",
        "satisfaisante",
        "fluide",
        "fiable",
        "pratique",
        "intéressante",
        "intéressantes",
        "commandes simples",
        "service fiable",
        "expérience d'achat",
        "expérience achat",
    ],
}

CAUSE_PRIORITY = [
    "Support client",
    "Qualité produit",
    "Prix",
    "Abandon panier / frais",
    "Manque d’engagement",
    "Satisfaction",
]


def create_output_folders() -> None:
    """Create report folders if they do not already exist."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def load_dataset() -> pd.DataFrame:
    """Load the churn-scored dataset."""
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Input dataset not found: {INPUT_PATH}")

    return pd.read_csv(INPUT_PATH)


def check_required_columns(df: pd.DataFrame) -> None:
    """Check that all columns needed by this script exist."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")


def normalize_text(text: object) -> str:
    """Normalize a comment for simple accent-insensitive keyword matching."""
    if pd.isna(text):
        return ""

    normalized = str(text).lower().strip()
    normalized = unicodedata.normalize("NFD", normalized)
    normalized = "".join(
        character
        for character in normalized
        if unicodedata.category(character) != "Mn"
    )
    return normalized


def has_comment(comment: object) -> bool:
    """Return True when the original comment is not empty or blank."""
    return bool(normalize_text(comment))


def detect_cause(comment: object, comment_type: object) -> str:
    """Detect the main cause from a customer comment using priority keyword rules."""
    normalized_comment = normalize_text(comment)
    normalized_comment_type = normalize_text(comment_type)

    if not normalized_comment:
        return ""

    # For the MVP, positive feedback is treated as satisfaction feedback.
    if normalized_comment_type == "positif":
        return "Satisfaction"

    engagement_keywords = [
        "consulte parfois",
        "je ne commande pas toujours",
        "pas toujours assez ciblees",
        "manque parfois de personnalisation",
        "sans vraie difference",
    ]
    if any(keyword in normalized_comment for keyword in engagement_keywords):
        return "Manque d’engagement"

    for cause in CAUSE_PRIORITY:
        normalized_keywords = [normalize_text(keyword) for keyword in CAUSE_KEYWORDS[cause]]
        if any(keyword in normalized_comment for keyword in normalized_keywords):
            return cause

    if normalized_comment_type == "neutre":
        return "Expérience générale"
    if normalized_comment_type == "negatif":
        return "Insatisfaction générale"

    return ""


def generate_action(row: pd.Series) -> str:
    """Generate a recommended CRM action from risk level and detected cause."""
    risk_level = row["risk_level"]
    comment_type = row["commentaire_type"]
    cause = row["cause_principale"]

    high_risk_actions = {
        "Support client": "Appel conseiller + traitement prioritaire du ticket",
        "Prix": "Coupon personnalisé -15% + offre limitée",
        "Abandon panier / frais": "Livraison gratuite ou réduction des frais",
        "Qualité produit": "Geste commercial + retour gratuit",
        "Manque d’engagement": "Campagne de réactivation personnalisée",
        "Satisfaction": "Renforcer la fidélité avec une offre premium",
        "Insatisfaction générale": "Contact proactif pour comprendre l’insatisfaction",
        "": "Campagne de rétention prioritaire",
    }

    medium_risk_actions = {
        "Support client": "Suivi support personnalisé",
        "Prix": "Offre promotionnelle ciblée",
        "Abandon panier / frais": "Relance panier avec avantage livraison",
        "Qualité produit": "Demande de feedback produit + geste léger",
        "Manque d’engagement": "Email de réengagement personnalisé",
        "Satisfaction": "Proposition programme fidélité",
        "Expérience générale": "Enquête satisfaction ciblée",
        "": "Suivi marketing standard",
    }

    if risk_level == "Élevé":
        return high_risk_actions.get(cause, "Campagne de rétention prioritaire")

    if risk_level == "Moyen":
        return medium_risk_actions.get(cause, "Suivi marketing standard")

    if risk_level == "Faible":
        if comment_type == "Positif" or cause == "Satisfaction":
            return "Programme fidélité / ambassadeur"
        if comment_type == "Négatif":
            return "Suivi préventif léger"
        if comment_type == "Neutre":
            return "Maintien relationnel + contenu personnalisé"
        return "Suivi standard"

    return "Suivi standard"


def generate_priority(row: pd.Series) -> str:
    """Generate a simple action priority label."""
    if row["risk_level"] == "Élevé" and row["commentaire_type"] == "Négatif":
        return "Très haute"
    if row["risk_level"] == "Élevé":
        return "Haute"
    if row["risk_level"] == "Moyen":
        return "Moyenne"
    if row["risk_level"] == "Faible":
        return "Faible"
    return ""


def generate_resume(row: pd.Series) -> str:
    """Generate a short readable explanation for the CRM prototype."""
    risk_level = row["risk_level"]
    comment_type = row["commentaire_type"]
    cause = row["cause_principale"]

    if risk_level == "Élevé" and not cause:
        return "Risque élevé sans commentaire disponible."
    if risk_level == "Élevé" and comment_type == "Négatif":
        return f"Risque élevé détecté avec insatisfaction liée à {cause.lower()}."
    if risk_level == "Élevé":
        return f"Risque élevé détecté avec cause principale : {cause or 'non renseignée'}."
    if risk_level == "Moyen" and cause == "Prix":
        return "Risque moyen avec sensibilité au prix."
    if risk_level == "Moyen" and cause:
        return f"Risque moyen avec attention recommandée sur {cause.lower()}."
    if risk_level == "Moyen":
        return "Risque moyen sans commentaire disponible."
    if risk_level == "Faible" and comment_type == "Positif":
        return "Client stable avec feedback positif."
    if risk_level == "Faible" and cause:
        return f"Client stable avec retour lié à {cause.lower()}."

    return "Client stable sans commentaire disponible."


def save_bar_chart(
    values: pd.Series,
    title: str,
    x_label: str,
    y_label: str,
    output_path: Path,
    horizontal: bool = False,
) -> None:
    """Save a simple bar chart using matplotlib."""
    plt.figure(figsize=(10, 6))

    if horizontal:
        values.sort_values().plot(kind="barh", color="#4C78A8")
    else:
        values.plot(kind="bar", color="#4C78A8")
        plt.xticks(rotation=30, ha="right")

    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def create_figures(df: pd.DataFrame) -> None:
    """Create and save the requested figures."""
    cause_distribution = (
        df["cause_principale"].replace("", "Sans commentaire / non détecté").value_counts()
    )
    save_bar_chart(
        cause_distribution,
        "Distribution des causes principales",
        "Cause principale",
        "Nombre de clients",
        FIGURES_DIR / "cause_principale_distribution.png",
    )

    cause_by_risk = pd.crosstab(
        df["risk_level"],
        df["cause_principale"].replace("", "Sans commentaire / non détecté"),
    )
    cause_by_risk.plot(kind="bar", stacked=True, figsize=(11, 6))
    plt.title("Causes principales par niveau de risque")
    plt.xlabel("Niveau de risque")
    plt.ylabel("Nombre de clients")
    plt.xticks(rotation=0)
    plt.legend(title="Cause principale", bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "cause_principale_by_risk_level.png", dpi=150)
    plt.close()

    priority_distribution = df["priorite_action"].value_counts()
    save_bar_chart(
        priority_distribution,
        "Distribution des priorités d'action",
        "Priorité",
        "Nombre de clients",
        FIGURES_DIR / "action_priority_distribution.png",
    )

    top_actions = df["action_recommandee"].value_counts().head(10)
    save_bar_chart(
        top_actions,
        "Top 10 des actions recommandées",
        "Nombre de clients",
        "Action recommandée",
        FIGURES_DIR / "action_recommandee_top10.png",
        horizontal=True,
    )


def save_summary_tables(df: pd.DataFrame) -> None:
    """Save summary tables used by the CRM prototype team."""
    nlp_summary = pd.DataFrame(
        {
            "cause_principale": df["cause_principale"]
            .replace("", "Sans commentaire / non détecté")
            .value_counts()
            .index,
            "nombre_clients": df["cause_principale"]
            .replace("", "Sans commentaire / non détecté")
            .value_counts()
            .values,
        }
    )
    nlp_summary["pourcentage"] = (
        nlp_summary["nombre_clients"] / len(df) * 100
    ).round(2)
    nlp_summary.to_csv(NLP_SUMMARY_PATH, index=False)

    action_summary = pd.DataFrame(
        {
            "action_recommandee": df["action_recommandee"].value_counts().index,
            "nombre_clients": df["action_recommandee"].value_counts().values,
        }
    )
    action_summary["pourcentage"] = (
        action_summary["nombre_clients"] / len(df) * 100
    ).round(2)
    action_summary.to_csv(ACTION_SUMMARY_PATH, index=False)


def print_summary(df: pd.DataFrame) -> None:
    """Print summary statistics after NLP and action generation."""
    clients_with_comments = df["commentaire_client"].apply(has_comment).sum()

    print("NLP comment analysis and CRM action summary")
    print(f"Total rows: {len(df)}")
    print(f"Clients with comments: {clients_with_comments}")

    print("\nCause principale distribution:")
    print(df["cause_principale"].replace("", "Sans commentaire / non détecté").value_counts())

    print("\nCause principale distribution by commentaire_type:")
    cause_by_type = pd.crosstab(
        df["commentaire_type"].replace("", "Sans commentaire"),
        df["cause_principale"].replace("", "Sans commentaire / non détecté"),
    )
    print(cause_by_type)

    print("\nAction recommandee distribution:")
    print(df["action_recommandee"].value_counts())

    print("\nPriorite action distribution:")
    print(df["priorite_action"].value_counts())

    print("\nRisk level distribution:")
    print(df["risk_level"].value_counts())

    top_columns = [
        "Customer_ID",
        "client_name",
        "churn_score_percent",
        "risk_level",
        "commentaire_type",
        "cause_principale",
        "action_recommandee",
    ]
    top_clients = df.sort_values("churn_score_percent", ascending=False).head(10)

    print("\nTop 10 highest-risk clients:")
    print(top_clients[top_columns].to_string(index=False))


def main() -> None:
    """Analyze comments and generate CRM retention actions."""
    create_output_folders()

    df = load_dataset()
    check_required_columns(df)

    enriched_df = df.copy()
    enriched_df["commentaire_client"] = enriched_df["commentaire_client"].fillna("")
    enriched_df["commentaire_type"] = enriched_df["commentaire_type"].fillna("")

    enriched_df["cause_principale"] = enriched_df.apply(
        lambda row: detect_cause(row["commentaire_client"], row["commentaire_type"]),
        axis=1,
    )
    enriched_df["action_recommandee"] = enriched_df.apply(generate_action, axis=1)
    enriched_df["priorite_action"] = enriched_df.apply(generate_priority, axis=1)
    enriched_df["resume_ia"] = enriched_df.apply(generate_resume, axis=1)

    enriched_df.to_csv(OUTPUT_PATH, index=False)
    save_summary_tables(enriched_df)
    create_figures(enriched_df)
    print_summary(enriched_df)

    print(f"\nPrototype dataset saved to: {OUTPUT_PATH}")
    print(f"NLP summary saved to: {NLP_SUMMARY_PATH}")
    print(f"Action summary saved to: {ACTION_SUMMARY_PATH}")
    print(f"Figures saved to: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
