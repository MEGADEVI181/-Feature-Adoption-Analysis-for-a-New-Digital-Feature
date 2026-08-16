"""Data loading and cleaning utilities"""

import pandas as pd
from pathlib import Path


# Project root folder
BASE_DIR = Path(__file__).resolve().parent.parent

# CSV file location
DATA_FILE = BASE_DIR / "feature_adoption_data.csv"


def load_data(path=None):
    """Load and clean the feature adoption dataset."""

    if path is None:
        path = DATA_FILE

    try:
        df = pd.read_csv(
            path,
            parse_dates=['signup_date', 'adoption_date'],
            dayfirst=False
        )

    except FileNotFoundError:
        raise FileNotFoundError(
            f"Dataset not found at: {path}\n"
            "Make sure feature_adoption_data.csv is inside "
            "the feature-adoption-analysis folder."
        )

    # Normalize feature adoption column
    # Supports both 0/1 and Yes/No datasets
    if df['feature_adopted'].dtype == 'object':
        df['feature_adopted'] = (
            df['feature_adopted']
            .astype(str)
            .str.strip()
            .str.lower()
            .map({
                'yes': 1,
                'no': 0,
                'true': 1,
                'false': 0,
                '1': 1,
                '0': 0
            })
        )

    df['feature_adopted'] = pd.to_numeric(
        df['feature_adopted'],
        errors='coerce'
    ).fillna(0).astype(int)

    # Convert days_to_adopt to numeric
    if 'days_to_adopt' in df.columns:
        df['days_to_adopt'] = pd.to_numeric(
            df['days_to_adopt'],
            errors='coerce'
        )

    # Remove duplicate users
    df = df.drop_duplicates(subset=['user_id'])

    return df


def apply_filters(df, filters: dict):
    """Apply dashboard filters to the dataframe."""

    d = df.copy()

    for col, val in filters.items():

        if val is None or val == 'All':
            continue

        if isinstance(val, (list, tuple, set)):
            d = d[d[col].isin(val)]

        else:
            d = d[d[col] == val]

    return d