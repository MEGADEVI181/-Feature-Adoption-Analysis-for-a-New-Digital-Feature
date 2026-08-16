"""Business analytics calculations."""

import pandas as pd


def _adopted_mask(df):
    """Return True for feature adopters."""

    if df["feature_adopted"].dtype == object:
        return (
            df["feature_adopted"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["yes", "1", "true", "adopted"])
        )

    return (
        pd.to_numeric(
            df["feature_adopted"],
            errors="coerce"
        )
        .fillna(0)
        .eq(1)
    )


def _retention_mask(series):
    """Convert retention values into True/False."""

    if series.dtype == object:
        return (
            series
            .astype(str)
            .str.strip()
            .str.lower()
            .eq("retained")
        )

    return (
        pd.to_numeric(
            series,
            errors="coerce"
        )
        .fillna(0)
        .eq(1)
    )


def _retention_rate(series):
    """Calculate retention percentage."""

    if len(series) == 0:
        return 0.0

    return _retention_mask(series).mean() * 100


# =========================================================
# KPI
# =========================================================

def kpis(df):
    """Calculate dashboard KPI values."""

    adopters = int(
        _adopted_mask(df).sum()
    )

    total_users = len(df)

    adoption_rate = (
        adopters / total_users * 100
        if total_users > 0
        else 0
    )

    monthly_revenue = pd.to_numeric(
        df["monthly_revenue"],
        errors="coerce"
    )

    lifetime_revenue = pd.to_numeric(
        df["lifetime_revenue"],
        errors="coerce"
    )

    days_to_adopt = pd.to_numeric(
        df["days_to_adopt"],
        errors="coerce"
    )

    return {
        "total_users": total_users,

        # app.py expects this exact name
        "feature_adopters": adopters,

        "adoption_rate": adoption_rate,

        "retention_30": _retention_rate(
            df["retention_30d"]
        ),

        "retention_60": _retention_rate(
            df["retention_60d"]
        ),

        "retention_90": _retention_rate(
            df["retention_90d"]
        ),

        "avg_revenue": monthly_revenue.mean(),

        "lifetime_revenue": lifetime_revenue.mean(),

        "avg_days_to_adopt": days_to_adopt.mean()
    }


# =========================================================
# ADOPTION BY SEGMENT / ANY COLUMN
# =========================================================

def adoption_by_segment(df, by="user_segment"):
    """
    Calculate feature adoption by any categorical column.

    Example:
        adoption_by_segment(df)
        adoption_by_segment(df, by="country")
        adoption_by_segment(df, by="device_type")
    """

    if by not in df.columns:
        raise KeyError(
            f"Column '{by}' does not exist in the dataset."
        )

    d = df.copy()

    d["_adopted"] = _adopted_mask(d)

    result = (
        d.groupby(by)
        .agg(
            total_users=("user_id", "count"),
            adopters=("_adopted", "sum")
        )
        .reset_index()
    )

    result["adoption_rate"] = (
        result["adopters"]
        / result["total_users"]
        * 100
    )

    return result.sort_values(
        "adoption_rate",
        ascending=False
    )


# =========================================================
# ADOPTION FUNNEL
# =========================================================

def adoption_funnel(df):
    """Create feature adoption funnel."""

    viewed = (
        pd.to_numeric(
            df["feature_views"],
            errors="coerce"
        )
        .fillna(0)
        .gt(0)
        .sum()
    )

    used = (
        pd.to_numeric(
            df["feature_usage_count"],
            errors="coerce"
        )
        .fillna(0)
        .gt(0)
        .sum()
    )

    adopted = int(
        _adopted_mask(df).sum()
    )

    return {
        "viewed": int(viewed),
        "used": int(used),
        "adopted": adopted
    }


# =========================================================
# REVENUE BY ADOPTION
# =========================================================

def revenue_by_adoption(df):
    """Compare revenue between adopters and non-adopters."""

    d = df.copy()

    d["adoption_status"] = _adopted_mask(d).map({
        True: "Adopters",
        False: "Non-Adopters"
    })

    d["monthly_revenue"] = pd.to_numeric(
        d["monthly_revenue"],
        errors="coerce"
    )

    d["lifetime_revenue"] = pd.to_numeric(
        d["lifetime_revenue"],
        errors="coerce"
    )

    result = (
        d.groupby("adoption_status")
        .agg(
            average_monthly_revenue=(
                "monthly_revenue",
                "mean"
            ),

            average_lifetime_revenue=(
                "lifetime_revenue",
                "mean"
            ),

            total_revenue=(
                "monthly_revenue",
                "sum"
            )
        )
        .reset_index()
    )

    return result