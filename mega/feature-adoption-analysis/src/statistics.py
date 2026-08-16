"""Statistical tests for association between adoption and retention/revenue"""
import numpy as np
import pandas as pd
from scipy import stats


def correlation_analysis(df: pd.DataFrame, col1: str, col2: str):
    clean = df[[col1, col2]].dropna()
    if len(clean) < 2:
        return {'pearson_r': None, 'p_value': None}
    r, p = stats.pearsonr(clean[col1], clean[col2])
    return {'pearson_r': r, 'p_value': p}


def chi2_test_adoption_vs_retention(df: pd.DataFrame, retention_col='retention_30d'):
    contingency = pd.crosstab(df['feature_adopted'], df[retention_col])
    if contingency.size == 0:
        return {'chi2': None}
    chi2, p, dof, expected = stats.chi2_contingency(contingency)
    return {'chi2': chi2, 'p_value': p, 'dof': dof}


def ttest_revenue_by_adoption(df: pd.DataFrame, revenue_col='monthly_revenue'):
    adopters = df[df['feature_adopted'] == 1][revenue_col].dropna()
    non = df[df['feature_adopted'] == 0][revenue_col].dropna()
    if len(adopters) < 2 or len(non) < 2:
        return {'t_stat': None, 'p_value': None}
    t, p = stats.ttest_ind(adopters, non, equal_var=False)
    # effect size (Cohen's d)
    pooled_sd = np.sqrt((adopters.var(ddof=1) + non.var(ddof=1)) / 2)
    d = (adopters.mean() - non.mean()) / pooled_sd if pooled_sd > 0 else 0
    return {'t_stat': t, 'p_value': p, 'cohens_d': d}
