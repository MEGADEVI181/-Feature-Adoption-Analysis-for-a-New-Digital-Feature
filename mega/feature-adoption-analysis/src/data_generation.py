"""Generate a realistic synthetic dataset for feature adoption analysis.

Usage: python src/data_generation.py --rows 5000
"""
import argparse
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import os


def random_dates(start_date, n, max_days=365):
    start = pd.to_datetime(start_date)
    return [start + timedelta(days=int(x)) for x in np.random.randint(0, max_days, size=n)]


def generate_dataset(n_rows=5000, seed=42, out_path='data/feature_adoption_data.csv'):
    random.seed(seed)
    np.random.seed(seed)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    user_ids = [f"U{100000 + i}" for i in range(n_rows)]

    # Signup dates over the last 12 months
    today = datetime.today().date()
    signup_dates = random_dates(today - timedelta(days=365), n_rows, max_days=365)

    age_groups = ['18-24', '25-34', '35-44', '45-54', '55+']
    genders = ['Male', 'Female', 'Other']
    countries = ['United States', 'Canada', 'United Kingdom', 'Germany', 'India', 'Brazil', 'Australia']
    device_types = ['Mobile', 'Desktop', 'Tablet']
    plans = ['Free', 'Premium']
    channels = ['Organic', 'Paid Ads', 'Referral', 'Email', 'Partner']
    user_segments = ['New Users', 'Active Users', 'Power Users', 'Low Engagement Users']

    age = np.random.choice(age_groups, size=n_rows, p=[0.2, 0.35, 0.25, 0.12, 0.08])
    gender = np.random.choice(genders, size=n_rows, p=[0.48, 0.5, 0.02])
    country = np.random.choice(countries, size=n_rows)
    device = np.random.choice(device_types, size=n_rows, p=[0.6, 0.35, 0.05])
    plan = np.random.choice(plans, size=n_rows, p=[0.7, 0.3])
    channel = np.random.choice(channels, size=n_rows, p=[0.5, 0.2, 0.15, 0.1, 0.05])
    segment = np.random.choice(user_segments, size=n_rows, p=[0.25, 0.45, 0.15, 0.15])

    # Engagement proxies
    monthly_sessions = np.clip(np.random.poisson(lam=6, size=n_rows) + (segment == 'Power Users') * 10, 0, None)
    feature_views = (monthly_sessions * np.random.uniform(0.1, 0.8, size=n_rows)).astype(int)
    feature_usage_count = (feature_views * np.random.uniform(0.2, 1.5, size=n_rows)).astype(int)

    # Probability of adoption depends on segment and plan
    base_prob = np.where(plan == 'Premium', 0.25, 0.12)
    seg_adjust = np.array([0.05 if s == 'New Users' else 0.25 if s == 'Active Users' else 0.5 if s == 'Power Users' else 0.05 for s in segment])
    prob = np.clip(base_prob + seg_adjust + (feature_usage_count > 3) * 0.1, 0, 0.95)

    adopted = np.random.binomial(1, prob)

    adoption_dates = []
    days_to_adopt = []
    for i in range(n_rows):
        if adopted[i]:
            adopt_delay = int(np.random.exponential(scale=15))  # days
            days_to_adopt.append(adopt_delay)
            adoption_dates.append(signup_dates[i] + timedelta(days=adopt_delay))
        else:
            days_to_adopt.append(None)
            adoption_dates.append(pd.NaT)

    # Retention: adopters have higher retention probabilities
    retention_30d = []
    retention_60d = []
    retention_90d = []
    churn_status = []
    monthly_revenue = []
    lifetime_revenue = []

    for i in range(n_rows):
        adopter = adopted[i] == 1
        sessions = monthly_sessions[i]
        # retention probabilities
        r30 = 0.6 if adopter else 0.35
        r60 = 0.5 if adopter else 0.25
        r90 = 0.4 if adopter else 0.18

        # tweak by engagement
        if sessions >= 15:
            r30 += 0.15; r60 += 0.1; r90 += 0.08
        if segment[i] == 'Low Engagement Users':
            r30 -= 0.15; r60 -= 0.1; r90 -= 0.08

        r30 = np.clip(r30, 0, 0.99)
        r60 = np.clip(r60, 0, 0.99)
        r90 = np.clip(r90, 0, 0.99)

        retention_30d.append(int(np.random.rand() < r30))
        retention_60d.append(int(np.random.rand() < r60))
        retention_90d.append(int(np.random.rand() < r90))

        churn = int((not adopted[i]) and (retention_30d[-1] == 0))
        churn_status.append('Churned' if churn else 'Active')

        # revenue: premium users and adopters generate more
        base_mrr = 0.0 if plan[i] == 'Free' else np.random.uniform(8, 30)
        activity_bonus = sessions * np.random.uniform(0.2, 1.5)
        adopter_bonus = 5.0 if adopted[i] else 0.0
        mrev = round(base_mrr + activity_bonus + adopter_bonus, 2)
        monthly_revenue.append(round(mrev, 2))
        # lifetime revenue: a function of monthly revenue and months active
        months_active = 1 + int(12 * np.random.beta(2, 5))
        lifetime_revenue.append(round(mrev * months_active + np.random.uniform(0, 50), 2))

    df = pd.DataFrame({
        'user_id': user_ids,
        'signup_date': [d.date().isoformat() for d in signup_dates],
        'age_group': age,
        'gender': gender,
        'country': country,
        'device_type': device,
        'subscription_plan': plan,
        'acquisition_channel': channel,
        'user_segment': segment,
        'monthly_sessions': monthly_sessions,
        'feature_views': feature_views,
        'feature_usage_count': feature_usage_count,
        'feature_adopted': adopted,
        'adoption_date': adoption_dates,
        'days_to_adopt': days_to_adopt,
        'retention_30d': retention_30d,
        'retention_60d': retention_60d,
        'retention_90d': retention_90d,
        'monthly_revenue': monthly_revenue,
        'lifetime_revenue': lifetime_revenue,
        'churn_status': churn_status,
    })

    # Ensure adoption_date column formatting
    df['adoption_date'] = pd.to_datetime(df['adoption_date']).dt.date

    df.to_csv(out_path, index=False)
    # also copy to root for convenience
    df.to_csv('feature_adoption_data.csv', index=False)
    print(f'Wrote {len(df)} rows to {out_path} and feature_adoption_data.csv')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--rows', type=int, default=5000)
    parser.add_argument('--out', type=str, default='data/feature_adoption_data.csv')
    args = parser.parse_args()
    generate_dataset(n_rows=args.rows, out_path=args.out)
