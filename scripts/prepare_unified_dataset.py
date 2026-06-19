from pathlib import Path
import random

import pandas as pd


# Fixed seed to make generated names and comments reproducible.
RANDOM_SEED = 42
COMMENT_RATE = 0.40
COMMENT_TYPE_TARGETS = {
    "Négatif": 0.65,
    "Neutre": 0.22,
    "Positif": 0.13,
}

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FEATURES_PATH = PROJECT_ROOT / "data" / "raw" / "ecommerce_customer_features.csv"
TARGETS_PATH = PROJECT_ROOT / "data" / "raw" / "ecommerce_customer_targets.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "smartretention_dataset_unified.csv"


FIRST_NAMES = [
    "Camille",
    "Nadia",
    "Sofia",
    "Julie",
    "Leila",
    "Manon",
    "Sarah",
    "Claire",
    "Emma",
    "Ines",
    "Lucas",
    "Thomas",
    "Mehdi",
    "Yanis",
    "Antoine",
    "Hugo",
    "Karim",
    "Nicolas",
    "Romain",
    "Alexandre",
]

LAST_NAMES = [
    "Martin",
    "Bernard",
    "Dubois",
    "Robert",
    "Richard",
    "Petit",
    "Durand",
    "Leroy",
    "Moreau",
    "Simon",
    "Laurent",
    "Lefebvre",
    "Michel",
    "Garcia",
    "David",
    "Bertrand",
    "Roux",
    "Vincent",
    "Fournier",
    "Morel",
]


COMMENT_TEMPLATES = {
    "support": [
        "Le service client met trop de temps à répondre à mes demandes.",
        "Le suivi de mes demandes au service client manque de clarté.",
        "Les réponses du support arrivent trop tard quand un problème se présente.",
        "Il faut relancer plusieurs fois pour obtenir une réponse utile du support.",
        "La résolution des problèmes prend trop de temps.",
        "Le service client devrait être plus réactif et plus précis.",
    ],
    "returns": [
        "J'ai retourné plusieurs produits car la qualité ne correspondait pas à mes attentes.",
        "Les retours sont trop fréquents et cela me fait douter de la qualité des produits.",
        "Certains articles ne correspondent pas assez bien à leur description.",
        "La qualité reçue est parfois irrégulière, ce qui entraîne des retours.",
        "Les produits commandés ne répondent pas toujours aux attentes annoncées.",
        "Les démarches de retour deviennent trop fréquentes après les commandes.",
    ],
    "prices": [
        "Les prix sont devenus trop élevés sans promotion intéressante.",
        "Je commande surtout pendant les promotions, sinon les prix me semblent trop chers.",
        "Les réductions ne sont pas assez attractives par rapport aux prix affichés.",
        "Les offres promotionnelles sont moins intéressantes qu'avant.",
        "Les prix manquent de compétitivité lorsque les remises sont faibles.",
        "Sans avantage clair, le panier devient vite trop coûteux.",
    ],
    "cart": [
        "J'abandonne souvent mon panier à cause des frais supplémentaires.",
        "Les frais de livraison apparaissent trop tard et font hésiter au moment de payer.",
        "Le passage au paiement pourrait être plus simple, surtout quand des frais s'ajoutent.",
        "Le panier devient moins intéressant quand les frais finaux augmentent.",
        "La validation de commande manque parfois de fluidité.",
        "Des frais inattendus rendent la finalisation de commande moins agréable.",
    ],
    "interest": [
        "Je ne trouve plus d'offres vraiment adaptées à mes besoins.",
        "Les recommandations ne correspondent plus vraiment à ce que je recherche.",
        "Je consulte moins la plateforme car je n'y trouve plus assez de valeur.",
        "Les offres reçues semblent moins pertinentes qu'avant.",
        "La plateforme donne moins envie de revenir régulièrement.",
        "Les propositions ne répondent plus assez bien aux besoins actuels.",
    ],
    "positive": [
        "L'expérience d'achat est satisfaisante.",
        "La plateforme est pratique et fiable.",
        "Le service est fluide et les offres sont intéressantes.",
        "Les commandes sont simples à passer et le suivi est clair.",
        "La navigation est agréable et les produits proposés sont pertinents.",
        "Le parcours d'achat est rapide, avec un service régulier.",
        "Les offres correspondent bien aux attentes et donnent envie de revenir.",
        "La plateforme inspire confiance pour commander régulièrement.",
        "Les produits sont bien présentés et l'expérience reste efficace.",
        "Le service fonctionne bien et les commandes se déroulent sans difficulté.",
    ],
    "neutral": [
        "L'expérience est correcte, mais il y a encore des points à améliorer.",
        "Je consulte parfois la plateforme, mais je ne commande pas toujours.",
        "Le service est acceptable, sans élément particulièrement marquant.",
        "La plateforme répond aux besoins de base, mais sans vraie différence.",
        "Les offres sont parfois utiles, mais pas toujours assez ciblées.",
        "Le parcours d'achat est convenable, avec quelques irritants mineurs.",
        "L'utilisation reste simple, même si l'ensemble pourrait être plus engageant.",
        "Les produits proposés sont corrects, sans coup de cœur particulier.",
        "L'expérience globale est stable, mais manque parfois de personnalisation.",
        "La plateforme est consultée de temps en temps, selon les besoins.",
    ],
}


def load_csv(path: Path) -> pd.DataFrame:
    """Load a CSV file and raise a clear error if it does not exist."""
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    return pd.read_csv(path)


def check_customer_id_column(df: pd.DataFrame, dataset_name: str) -> None:
    """Check that the Customer_ID column exists in a dataset."""
    if "Customer_ID" not in df.columns:
        raise ValueError(
            f"La colonne obligatoire 'Customer_ID' est absente du fichier {dataset_name}."
        )


def fill_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Fill numeric columns with the median and categorical columns with the mode."""
    df = df.copy()

    numeric_columns = df.select_dtypes(include=["number"]).columns
    categorical_columns = df.select_dtypes(exclude=["number"]).columns

    for column in numeric_columns:
        median_value = df[column].median()
        df[column] = df[column].fillna(median_value)

    for column in categorical_columns:
        if column == "Customer_ID":
            continue

        mode_values = df[column].mode(dropna=True)
        fill_value = mode_values.iloc[0] if not mode_values.empty else ""
        df[column] = df[column].fillna(fill_value)

    return df


def add_client_names(df: pd.DataFrame, rng: random.Random) -> pd.DataFrame:
    """Add realistic fictitious client names."""
    df = df.copy()
    first_names = [rng.choice(FIRST_NAMES) for _ in range(len(df))]
    last_names = [rng.choice(LAST_NAMES) for _ in range(len(df))]
    df["client_name"] = [f"{first} {last}" for first, last in zip(first_names, last_names)]
    return df


def get_profile_thresholds(df: pd.DataFrame) -> dict:
    """Calculate thresholds from the dataset to define low and high values."""
    return {
        "satisfaction_low": df["satisfaction_score"].quantile(0.30),
        "satisfaction_high": df["satisfaction_score"].quantile(0.70),
        "satisfaction_median": df["satisfaction_score"].median(),
        "support_low": df["customer_support_tickets"].quantile(0.30),
        "support_high": df["customer_support_tickets"].quantile(0.70),
        "return_high": df["return_rate"].quantile(0.70),
        "return_median": df["return_rate"].median(),
        "review_low": df["product_review_score_avg"].quantile(0.30),
        "review_high": df["product_review_score_avg"].quantile(0.70),
        "review_median": df["product_review_score_avg"].median(),
        "price_high": df["price_sensitivity_index"].quantile(0.70),
        "discount_high": df["discount_usage_rate"].quantile(0.70),
        "cart_high": df["cart_abandonment_rate"].quantile(0.70),
        "cart_median": df["cart_abandonment_rate"].median(),
        "days_high": df["days_since_last_purchase"].quantile(0.70),
        "engagement_low": df["engagement_score"].quantile(0.30),
        "engagement_high": df["engagement_score"].quantile(0.70),
        "engagement_median": df["engagement_score"].median(),
    }


def positive_profile_score(row: pd.Series, thresholds: dict) -> int:
    """Score customers who are most likely to leave a positive comment."""
    score = 0
    score += row["satisfaction_score"] >= thresholds["satisfaction_high"]
    score += row["engagement_score"] >= thresholds["engagement_high"]
    score += row["product_review_score_avg"] >= thresholds["review_high"]
    score += row["customer_support_tickets"] <= thresholds["support_low"]
    score += row["return_rate"] <= thresholds["return_median"]
    return int(score)


def negative_profile_score(row: pd.Series, thresholds: dict) -> int:
    """Score customers who match the strongest negative business rules."""
    score = 0
    score += (
        row["satisfaction_score"] <= thresholds["satisfaction_low"]
        and row["customer_support_tickets"] >= thresholds["support_high"]
    ) * 3
    score += (
        row["return_rate"] >= thresholds["return_high"]
        and row["product_review_score_avg"] <= thresholds["review_low"]
    ) * 3
    score += (
        row["price_sensitivity_index"] >= thresholds["price_high"]
        and row["discount_usage_rate"] >= thresholds["discount_high"]
    ) * 2
    score += (row["cart_abandonment_rate"] >= thresholds["cart_high"]) * 2
    score += (
        row["days_since_last_purchase"] >= thresholds["days_high"]
        and row["engagement_score"] <= thresholds["engagement_low"]
    ) * 3
    score += row["satisfaction_score"] <= thresholds["satisfaction_low"]
    score += row["engagement_score"] <= thresholds["engagement_low"]
    return int(score)


def neutral_profile_score(row: pd.Series, thresholds: dict) -> float:
    """Score average profiles higher for neutral comments."""
    distance = 0
    distance += abs(row["satisfaction_score"] - thresholds["satisfaction_median"])
    distance += abs(row["engagement_score"] - thresholds["engagement_median"])
    distance += abs(row["product_review_score_avg"] - thresholds["review_median"])
    distance += abs(row["return_rate"] - thresholds["return_median"]) * 10
    distance += abs(row["cart_abandonment_rate"] - thresholds["cart_median"]) * 10
    return -float(distance)


def select_negative_category(row: pd.Series, thresholds: dict) -> str:
    """Select the most logical negative comment category for one customer profile."""
    if (
        row["satisfaction_score"] <= thresholds["satisfaction_low"]
        and row["customer_support_tickets"] >= thresholds["support_high"]
    ):
        return "support"

    if (
        row["return_rate"] >= thresholds["return_high"]
        and row["product_review_score_avg"] <= thresholds["review_low"]
    ):
        return "returns"

    if (
        row["price_sensitivity_index"] >= thresholds["price_high"]
        and row["discount_usage_rate"] >= thresholds["discount_high"]
    ):
        return "prices"

    if row["cart_abandonment_rate"] >= thresholds["cart_high"]:
        return "cart"

    if (
        row["days_since_last_purchase"] >= thresholds["days_high"]
        and row["engagement_score"] <= thresholds["engagement_low"]
    ):
        return "interest"

    fallback_scores = {
        "support": thresholds["satisfaction_high"] - row["satisfaction_score"],
        "returns": row["return_rate"] - thresholds["return_median"],
        "prices": row["price_sensitivity_index"] + row["discount_usage_rate"],
        "cart": row["cart_abandonment_rate"],
        "interest": row["days_since_last_purchase"] - row["engagement_score"],
    }
    return max(fallback_scores, key=fallback_scores.get)


def get_comment_type_counts(comment_count: int) -> dict:
    """Calculate target counts for each comment type."""
    negative_count = round(comment_count * COMMENT_TYPE_TARGETS["Négatif"])
    neutral_count = round(comment_count * COMMENT_TYPE_TARGETS["Neutre"])
    positive_count = comment_count - negative_count - neutral_count
    return {
        "Négatif": negative_count,
        "Neutre": neutral_count,
        "Positif": positive_count,
    }


def ranked_indices(df: pd.DataFrame, score_function, thresholds: dict) -> list:
    """Return row indices sorted by profile score."""
    scored_rows = [
        (score_function(row, thresholds), position, index)
        for position, (index, row) in enumerate(df.iterrows())
    ]
    scored_rows.sort(reverse=True)
    return [index for _, _, index in scored_rows]


def take_ranked_indices(
    ranked_candidates: list,
    selected_indices: set,
    needed_count: int,
) -> list:
    """Take the highest ranked indices that have not already been selected."""
    chosen_indices = []
    for index in ranked_candidates:
        if index in selected_indices:
            continue
        chosen_indices.append(index)
        selected_indices.add(index)
        if len(chosen_indices) == needed_count:
            break
    return chosen_indices


def add_client_comments(df: pd.DataFrame, rng: random.Random) -> pd.DataFrame:
    """Add French comments for around 40% of customers based on their profile."""
    df = df.copy()
    thresholds = get_profile_thresholds(df)

    comment_count = round(len(df) * COMMENT_RATE)
    type_counts = get_comment_type_counts(comment_count)
    selected_indices = set()
    selected_comment_data = {}

    positive_indices = take_ranked_indices(
        ranked_indices(df, positive_profile_score, thresholds),
        selected_indices,
        type_counts["Positif"],
    )
    negative_indices = take_ranked_indices(
        ranked_indices(df, negative_profile_score, thresholds),
        selected_indices,
        type_counts["Négatif"],
    )
    neutral_indices = take_ranked_indices(
        ranked_indices(df, neutral_profile_score, thresholds),
        selected_indices,
        type_counts["Neutre"],
    )

    for index in positive_indices:
        selected_comment_data[index] = ("positive", "Positif")

    for index in negative_indices:
        category = select_negative_category(df.loc[index], thresholds)
        selected_comment_data[index] = (category, "Négatif")

    for index in neutral_indices:
        selected_comment_data[index] = ("neutral", "Neutre")

    comments = []
    comment_types = []

    for index in df.index:
        if index not in selected_comment_data:
            comments.append("")
            comment_types.append("")
            continue

        category, comment_type = selected_comment_data[index]
        comments.append(rng.choice(COMMENT_TEMPLATES[category]))
        comment_types.append(comment_type)

    df["commentaire_client"] = comments
    df["commentaire_type"] = comment_types
    return df


def print_summary(df: pd.DataFrame) -> None:
    """Print useful summary information about the final dataset."""
    total_rows = len(df)
    clients_with_comments = (df["commentaire_client"] != "").sum()
    comment_percentage = (clients_with_comments / total_rows * 100) if total_rows else 0

    print("\nResume du dataset unifie")
    print(f"Nombre total de lignes : {total_rows}")
    print(
        "Clients avec commentaire : "
        f"{clients_with_comments} ({comment_percentage:.2f}%)"
    )

    print("\nDistribution de commentaire_type :")
    print(df["commentaire_type"].replace("", "Sans commentaire").value_counts(dropna=False))

    if "churned" in df.columns:
        print("\nDistribution de churned :")
        print(df["churned"].value_counts(dropna=False))


def main() -> None:
    """Prepare the unified SmartRetention CRM dataset."""
    rng = random.Random(RANDOM_SEED)

    features = load_csv(FEATURES_PATH)
    targets = load_csv(TARGETS_PATH)

    check_customer_id_column(features, "ecommerce_customer_features.csv")
    check_customer_id_column(targets, "ecommerce_customer_targets.csv")

    unified = features.merge(targets, on="Customer_ID", how="inner")

    print(f"Nombre de lignes dans features : {len(features)}")
    print(f"Nombre de lignes dans targets : {len(targets)}")
    print(f"Nombre de lignes apres fusion : {len(unified)}")

    unified = fill_missing_values(unified)
    unified = add_client_names(unified, rng)
    unified = add_client_comments(unified, rng)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    unified.to_csv(OUTPUT_PATH, index=False)

    print(f"\nDataset unifie exporte vers : {OUTPUT_PATH}")
    print_summary(unified)


if __name__ == "__main__":
    main()
