"""Visualization functions for Feature Adoption Analysis."""

import pandas as pd
import plotly.express as px


# ---------------------------------------------------------
# 1. ADOPTION BAR
# ---------------------------------------------------------
def adoption_bar(df):
    """Create feature adoption rate bar chart by user segment."""

    if "user_segment" not in df.columns:
        return px.bar(title="Feature Adoption by Segment")

    data = df.copy()

    # Convert adoption to 0/1 if necessary
    if data["feature_adopted"].dtype == object:
        data["adopted"] = (
            data["feature_adopted"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["yes", "1", "true", "adopted"])
            .astype(int)
        )
    else:
        data["adopted"] = pd.to_numeric(
            data["feature_adopted"],
            errors="coerce"
        ).fillna(0)

    result = (
        data.groupby("user_segment")
        .agg(
            total_users=("user_id", "count"),
            adopters=("adopted", "sum")
        )
        .reset_index()
    )

    result["adoption_rate"] = (
        result["adopters"]
        / result["total_users"]
        * 100
    )

    return px.bar(
        result,
        x="user_segment",
        y="adoption_rate",
        text="adoption_rate",
        title="Feature Adoption Rate by User Segment",
        labels={
            "user_segment": "User Segment",
            "adoption_rate": "Adoption Rate (%)"
        }
    ).update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )


# ---------------------------------------------------------
# 2. FUNNEL
# ---------------------------------------------------------
def funnel_figure(funnel):
    """Create feature adoption funnel."""

    # Dictionary format
    if isinstance(funnel, dict):

        viewed = funnel.get("viewed", 0)
        used = funnel.get("used", 0)
        adopted = funnel.get("adopted", 0)

    # DataFrame format
    elif isinstance(funnel, pd.DataFrame):

        if "viewed" in funnel.columns:
            viewed = funnel["viewed"].iloc[0]
        else:
            viewed = 0

        if "used" in funnel.columns:
            used = funnel["used"].iloc[0]
        else:
            used = 0

        if "adopted" in funnel.columns:
            adopted = funnel["adopted"].iloc[0]
        else:
            adopted = 0

    else:
        viewed = 0
        used = 0
        adopted = 0

    stages = [
        "Feature Viewed",
        "Feature Used",
        "Feature Adopted"
    ]

    values = [
        viewed,
        used,
        adopted
    ]

    return px.funnel(
        x=values,
        y=stages,
        title="Feature Adoption Funnel"
    )


# ---------------------------------------------------------
# 3. ADOPTION TREND
# ---------------------------------------------------------
def trend_adoption(df):
    """Create feature adoption trend over time."""

    data = df.copy()

    data["signup_date"] = pd.to_datetime(
        data["signup_date"],
        errors="coerce"
    )

    # Create month column
    data["month"] = data["signup_date"].dt.to_period("M").astype(str)

    if data["feature_adopted"].dtype == object:
        data["adopted"] = (
            data["feature_adopted"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["yes", "1", "true", "adopted"])
            .astype(int)
        )
    else:
        data["adopted"] = pd.to_numeric(
            data["feature_adopted"],
            errors="coerce"
        ).fillna(0)

    trend = (
        data.groupby("month")
        .agg(
            total_users=("user_id", "count"),
            adopters=("adopted", "sum")
        )
        .reset_index()
    )

    trend["adoption_rate"] = (
        trend["adopters"]
        / trend["total_users"]
        * 100
    )

    return px.line(
        trend,
        x="month",
        y="adoption_rate",
        markers=True,
        title="Feature Adoption Trend",
        labels={
            "month": "Month",
            "adoption_rate": "Adoption Rate (%)"
        }
    )


# ---------------------------------------------------------
# 4. RETENTION CHART
# ---------------------------------------------------------
def retention_figure(df):
    """Compare retention between adopters and non-adopters."""

    rows = []

    for status, value in [
        ("Adopters", 1),
        ("Non-Adopters", 0)
    ]:

        subset = df[df["feature_adopted"] == value]

        if subset.empty:
            continue

        for period, column in [
            ("30-Day", "retention_30d"),
            ("60-Day", "retention_60d"),
            ("90-Day", "retention_90d")
        ]:

            series = subset[column]

            if series.dtype == object:

                rate = (
                    series
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    .eq("retained")
                    .mean()
                    * 100
                )

            else:

                rate = (
                    pd.to_numeric(
                        series,
                        errors="coerce"
                    )
                    .fillna(0)
                    .mean()
                    * 100
                )

            rows.append({
                "Adoption Status": status,
                "Retention Period": period,
                "Retention Rate": rate
            })

    result = pd.DataFrame(rows)

    return px.bar(
        result,
        x="Retention Period",
        y="Retention Rate",
        color="Adoption Status",
        barmode="group",
        range_y=[0, 100],
        text="Retention Rate",
        title="Retention: Adopters vs Non-Adopters"
    ).update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )


# ---------------------------------------------------------
# 5. REVENUE CHART
# ---------------------------------------------------------
def revenue_figure(df):
    """Compare revenue between adopters and non-adopters."""

    return px.bar(
        df,
        x="adoption_status",
        y="average_monthly_revenue",
        text="average_monthly_revenue",
        title="Average Monthly Revenue by Adoption",
        labels={
            "adoption_status": "Adoption Status",
            "average_monthly_revenue": "Average Monthly Revenue"
        }
    ).update_traces(
        texttemplate="₹%{text:.2f}",
        textposition="outside"
    )


# ---------------------------------------------------------
# 6. SEGMENT FIGURE
# ---------------------------------------------------------
def segment_figure(df):
    """Create segment adoption chart."""

    return adoption_bar(df)