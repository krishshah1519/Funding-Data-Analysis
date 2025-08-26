import streamlit as st
import pandas as pd
import plotly.express as px

# Set page configuration
st.set_page_config(layout="wide", page_title="Indian Startup Funding EDA")

# Load the cleaned data
@st.cache_data
def load_data():
    df = pd.read_csv('../data/processed/funding_clean.csv')
    df['year'] = df['year'].astype(int)
    return df

df = load_data()

# --- HEADER ---
st.title("📊 Indian Startup Funding Analysis (2018-2021)")
st.markdown("Explore funding trends in the Indian startup ecosystem.")

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filters")
selected_years = st.sidebar.multiselect(
    "Select Year(s)",
    options=sorted(df['year'].unique()),
    default=sorted(df['year'].unique())
)

all_sectors = df['sector'].dropna().unique()
# Let's show top 15 sectors for cleaner multiselect
top_sectors_list = df['sector'].value_counts().nlargest(15).index.tolist()
selected_sectors = st.sidebar.multiselect(
    "Select Sector(s)",
    options=sorted(top_sectors_list),
    default=top_sectors_list[:5] # Default to top 5
)

all_cities = df['city'].dropna().unique()
top_cities_list = df['city'].value_counts().nlargest(15).index.tolist()
selected_cities = st.sidebar.multiselect(
    "Select City/Region(s)",
    options=sorted(top_cities_list),
    default=['Bengaluru', 'Delhi-NCR', 'Mumbai']
)

# Filter the dataframe based on selection
if not selected_years or not selected_sectors or not selected_cities:
    st.warning("Please select at least one option from each filter.")
    st.stop()

filtered_df = df[
    (df['year'].isin(selected_years)) &
    (df['sector'].isin(selected_sectors)) &
    (df['city'].isin(selected_cities))
]

# --- MAIN PANEL ---

# Key Metrics
total_funding = filtered_df['amount_in_crores'].sum()
num_deals = len(filtered_df)
avg_deal_size = filtered_df['amount_in_crores'].mean()

col1, col2, col3 = st.columns(3)
col1.metric("Total Funding (Cr)", f"₹ {total_funding:,.0f}")
col2.metric("Number of Deals", f"{num_deals}")
col3.metric("Average Deal Size (Cr)", f"₹ {avg_deal_size:,.2f}")

st.markdown("---")

# --- VISUALIZATIONS ---

# 1. Yearly Funding Trend
st.subheader("Funding Trend Over Time")
yearly_funding = filtered_df.groupby('year')['amount_in_crores'].sum().reset_index()
fig_yearly = px.line(
    yearly_funding,
    x='year',
    y='amount_in_crores',
    title="Total Funding per Year",
    markers=True
)
fig_yearly.update_layout(yaxis_tickprefix='₹', yaxis_ticksuffix=' Cr')
st.plotly_chart(fig_yearly, use_container_width=True)


# 2. Funding by Sector and City
col_sector, col_city = st.columns(2)

with col_sector:
    st.subheader("Funding by Sector")
    sector_funding = filtered_df.groupby('sector')['amount_in_crores'].sum().sort_values(ascending=False).reset_index()
    fig_sector = px.bar(
        sector_funding,
        x='amount_in_crores',
        y='sector',
        orientation='h',
        title="Total Funding per Sector"
    )
    fig_sector.update_layout(xaxis_title="Funding (INR Crores)", yaxis_title="")
    st.plotly_chart(fig_sector, use_container_width=True)

with col_city:
    st.subheader("Funding by City")
    city_funding = filtered_df.groupby('city')['amount_in_crores'].sum().sort_values(ascending=False).reset_index()
    fig_city = px.bar(
        city_funding,
        x='amount_in_crores',
        y='city',
        orientation='h',
        title="Total Funding per City"
    )
    fig_city.update_layout(xaxis_title="Funding (INR Crores)", yaxis_title="")
    st.plotly_chart(fig_city, use_container_width=True)

# 3. Raw Data Table
st.markdown("---")
st.subheader("Browse Funding Deals")
st.dataframe(filtered_df[['date', 'company', 'sector', 'city', 'stage', 'amount_in_crores']].sort_values('date', ascending=False).reset_index(drop=True))