import streamlit as st
import pandas as pd
from src.data_cleaning import load_data, apply_filters
from src.analytics import kpis, adoption_by_segment, adoption_funnel, revenue_by_adoption
from src.visualizations import adoption_bar, funnel_figure, trend_adoption
from src.statistics import correlation_analysis, chi2_test_adoption_vs_retention, ttest_revenue_by_adoption


st.set_page_config(page_title='Feature Adoption Analysis', layout='wide')


@st.cache_data
def get_data():
    return load_data()


df = get_data()

st.sidebar.title('Filters')
countries = ['All'] + sorted(df['country'].dropna().unique().tolist())
age_groups = ['All'] + sorted(df['age_group'].dropna().unique().tolist())
plans = ['All'] + sorted(df['subscription_plan'].dropna().unique().tolist())
devices = ['All'] + sorted(df['device_type'].dropna().unique().tolist())
channels = ['All'] + sorted(df['acquisition_channel'].dropna().unique().tolist())
segments = ['All'] + sorted(df['user_segment'].dropna().unique().tolist())

sel_country = st.sidebar.selectbox('Country', countries)
sel_age = st.sidebar.selectbox('Age Group', age_groups)
sel_plan = st.sidebar.selectbox('Subscription Plan', plans)
sel_device = st.sidebar.selectbox('Device Type', devices)
sel_channel = st.sidebar.selectbox('Acquisition Channel', channels)
sel_segment = st.sidebar.selectbox('User Segment', segments)
sel_adopt = st.sidebar.selectbox('Feature Adoption', ['All', 'Adopted', 'Not Adopted'])

filters = {}
if sel_country != 'All': filters['country'] = sel_country
if sel_age != 'All': filters['age_group'] = sel_age
if sel_plan != 'All': filters['subscription_plan'] = sel_plan
if sel_device != 'All': filters['device_type'] = sel_device
if sel_channel != 'All': filters['acquisition_channel'] = sel_channel
if sel_segment != 'All': filters['user_segment'] = sel_segment
if sel_adopt != 'All': filters['feature_adopted'] = 1 if sel_adopt == 'Adopted' else 0

df_f = apply_filters(df, filters)

st.sidebar.download_button('Download CSV', df_f.to_csv(index=False).encode('utf-8'), file_name='filtered_feature_adoption.csv')

page = st.sidebar.radio('Pages', ['Executive Overview','User Segment Analysis','Retention Analysis','Revenue Analysis','Insights & Recommendations'])

if page == 'Executive Overview':
    st.title('Feature Adoption — Executive Overview')
    stats = kpis(df_f)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric('Total Users', stats['total_users'])
    col2.metric('Feature Adoption Rate', f"{stats['adoption_rate']:.1f}%")
    col3.metric('Total Adopters', stats['feature_adopters'])
    col4.metric('Avg Days to Adopt', f"{stats['avg_days_to_adopt']:.1f}" if stats['avg_days_to_adopt'] else '—')

    funnel = adoption_funnel(df_f)
    st.plotly_chart(funnel_figure(funnel), use_container_width=True)

    st.subheader('Monthly Adoption Trend')
    st.plotly_chart(trend_adoption(df_f), use_container_width=True)

    st.subheader('Top Adoption Segments')
    st.plotly_chart(adoption_bar(df_f, by='user_segment'), use_container_width=True)

elif page == 'User Segment Analysis':
    st.title('User Segment Analysis')
    seg = adoption_by_segment(df_f, by='user_segment')
    st.dataframe(seg)
    st.plotly_chart(adoption_bar(df_f, by='subscription_plan'), use_container_width=True)

elif page == 'Retention Analysis':
    st.title('Retention Analysis')
    adopters = df_f[df_f['feature_adopted'] == 1]
    non = df_f[df_f['feature_adopted'] == 0]
    cols = st.columns(3)
    cols[0].metric('30d Retention (Adopters)', f"{adopters['retention_30d'].mean()*100:.1f}%")
    cols[1].metric('60d Retention (Adopters)', f"{adopters['retention_60d'].mean()*100:.1f}%")
    cols[2].metric('90d Retention (Adopters)', f"{adopters['retention_90d'].mean()*100:.1f}%")

    st.write('Retention comparison (Adopters vs Non-Adopters)')
    retention_df = pd.DataFrame({
        'group': ['Adopters','Non-Adopters'],
        '30d': [adopters['retention_30d'].mean()*100, non['retention_30d'].mean()*100],
        '60d': [adopters['retention_60d'].mean()*100, non['retention_60d'].mean()*100],
        '90d': [adopters['retention_90d'].mean()*100, non['retention_90d'].mean()*100],
    })
    st.dataframe(retention_df)

    chi = chi2_test_adoption_vs_retention(df_f)
    st.write('Chi-square test (adoption vs 30d retention):', chi)

elif page == 'Revenue Analysis':
    st.title('Revenue Analysis')
    rev = revenue_by_adoption(df_f)
    st.metric('Avg Monthly Revenue (Adopters)', f"${rev['avg_monthly_adopters']:.2f}")
    st.metric('Avg Monthly Revenue (Non-Adopters)', f"${rev['avg_monthly_non']:.2f}")
    ttest = ttest_revenue_by_adoption(df_f)
    st.write('Revenue t-test (adopters vs non-adopters):', ttest)

elif page == 'Insights & Recommendations':
    st.title('Insights & Recommendations')
    st.write('Automatically generated insights based on current filters:')
    segs = adoption_by_segment(df_f, by='user_segment')
    best = segs.iloc[0]
    worst = segs.iloc[-1]
    st.write(f"Highest adoption segment: {best['user_segment']} ({best['adoption_rate']:.1f}%)")
    st.write(f"Lowest adoption segment: {worst['user_segment']} ({worst['adoption_rate']:.1f}%)")
    st.write('Note: these are associations, not causation.')
