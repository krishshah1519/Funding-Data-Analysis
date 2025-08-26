# %% [markdown]
# # Indian Startup Funding EDA (2018-2021)
#
# This notebook performs a comprehensive Exploratory Data Analysis on the Indian startup ecosystem funding data.
#
# **Objectives:**
# 1.  Load and merge datasets from multiple years.
# 2.  Clean and preprocess the data, focusing on funding amounts, dates, and categorical features.
# 3.  Visualize key trends in funding over time, by sector, and by city.
# 4.  Identify top investors and understand investment stage distributions.

# %%
# Import essential libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import glob  # For finding files
import re

# Set plotting styles
sns.set_style('whitegrid')
plt.style.use('fivethirtyeight')

# %% [markdown]
# ## 1. Data Loading and Initial Inspection
#
# We'll load all CSV files from the `data/raw` directory and concatenate them into a single DataFrame. The dataset seems to be split into files from 2018 onwards, which we'll handle.

# %%
# Load all datasets and combine them
path = '../data/raw/'
all_files = glob.glob(path + "*.csv")

li = []

for filename in all_files:
    df = pd.read_csv(filename)
    li.append(df)

df = pd.concat(li, axis=0, ignore_index=True)

print("Shape of the combined dataset:", df.shape)
df.head()

# %%
df.info()

# %% [markdown]
# ## 2. Data Cleaning (The 80/20 Core Task)
#
# This is the most critical step. Cleaning the `Amount` column and standardizing categorical data will enable 80% of our analysis.

# %%
# Standardize column names to snake_case
df.columns = df.columns.str.lower().str.replace(' ', '_').str.replace(' disguised', '')


# %% [markdown]
# ### 2.1. Cleaning the 'Amount' Column
#
# The `amount` column is messy. It contains values in USD, INR, with commas, and text like "undisclosed". We will create a function to convert everything to a standard unit (INR Crores).
#
# **Assumptions:**
# - 1 USD = 75 INR
# - We'll convert the final amount to Crores for better readability.

# %%
def clean_amount(amount):
    """
    Cleans and converts the funding amount to INR Crores.
    Handles: $, Crores, Lakhs, commas, and undisclosed values.
    """
    if isinstance(amount, str):
        amount = amount.lower()
        amount = amount.replace(',', '')
        amount = amount.replace('+', '')

        if 'undisclosed' in amount or 'nan' in amount:
            return np.nan

        if '$' in amount:
            value = float(re.findall(r'(\d+\.?\d*)', amount)[0])
            return (value * 75) / 10 ** 7  # Convert USD to INR Crores
        elif 'cr' in amount:
            value = float(re.findall(r'(\d+\.?\d*)', amount)[0])
            return value  # Already in Crores
        elif 'lakh' in amount:
            value = float(re.findall(r'(\d+\.?\d*)', amount)[0])
            return value / 100  # Convert Lakhs to Crores

    try:
        # For numeric values, assume they are in INR and convert to Crores
        return float(amount) / 10 ** 7
    except (ValueError, TypeError):
        return np.nan


# Apply the cleaning function
df['amount_in_crores'] = df['amount'].apply(clean_amount)

df[['amount', 'amount_in_crores']].sample(10)

# %% [markdown]
# ### 2.2. Cleaning 'Date' and Creating Time Features

# %%
# The date column has multiple formats, let's standardize it.
# Some dates might be invalid, so we use `errors='coerce'`.
df['date'] = pd.to_datetime(df['date'], errors='coerce')

# Drop rows where date could not be parsed
df.dropna(subset=['date'], inplace=True)

# Create Year, Month, and Quarter
df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month_name()
df['quarter'] = df['date'].dt.quarter

df[['date', 'year', 'month']].head()

# %% [markdown]
# ### 2.3. Standardizing Categorical Data (City & Sector)

# %%
# Clean the 'headquarter' / 'hq' column (whichever exists)
city_col = 'headquarter' if 'headquarter' in df.columns else 'hq'

# Unify city names
df[city_col] = df[city_col].str.strip().str.title()
city_map = {
    'Bangalore': 'Bengaluru',
    'New Delhi': 'Delhi-NCR',
    'Delhi': 'Delhi-NCR',
    'Gurgaon': 'Delhi-NCR',
    'Noida': 'Delhi-NCR',
    'Gurugram': 'Delhi-NCR'
}
df['city'] = df[city_col].replace(city_map)

# Clean the 'sector' column
df['sector'] = df['sector'].str.strip().str.title()
sector_map = {
    'Edtech': 'Ed-Tech',
    'Edutech': 'Ed-Tech',
    'E-Commerce': 'E-commerce',
    'Ecommerce': 'E-commerce',
    'Fintech': 'Fin-Tech',
    'Financial Technology': 'Fin-Tech'
}
df['sector'] = df['sector'].replace(sector_map)

# %% [markdown]
# ### 2.4. Handling Missing Values and Final Touches

# %%
# Drop rows that are fundamentally unusable for our analysis
# We need at least the company name, sector, and funding amount.
df.dropna(subset=['company/brand', 'sector', 'amount_in_crores'], inplace=True)

# Split multiple investors into a list
df['investors'] = df['investors'].fillna('Unknown').str.split(', ')

# Create a final clean DataFrame
final_df = df[[
    'date', 'year', 'month', 'quarter', 'company/brand', 'sector',
    'city', 'stage', 'amount_in_crores', 'investors'
]].copy()

final_df.rename(columns={'company/brand': 'company'}, inplace=True)

print("Shape of the cleaned dataset:", final_df.shape)
final_df.isnull().sum()

# %% [markdown]
# ## 3. Exploratory Data Analysis (Visualizations)
#
# Now we can derive insights from our cleaned data.

# %% [markdown]
# ### 3.1. Total Funding Over The Years
#
# How has the funding landscape evolved?

# %%
yearly_funding = final_df.groupby('year')['amount_in_crores'].sum().reset_index()

fig = px.line(
    yearly_funding,
    x='year',
    y='amount_in_crores',
    title='Total Startup Funding in India per Year (in INR Crores)',
    labels={'year': 'Year', 'amount_in_crores': 'Total Funding (INR Crores)'},
    markers=True
)
fig.update_layout(yaxis_tickprefix='₹')
fig.show()

# %% [markdown]
# ### 3.2. Top Sectors by Funding
#
# Which sectors attract the most investment?

# %%
# To make the chart readable, we'll group smaller sectors into 'Other'
top_n = 10
sector_funding = final_df.groupby('sector')['amount_in_crores'].sum().sort_values(ascending=False)
top_sectors = sector_funding.head(top_n)

# Create a consolidated dataframe
top_sectors_df = top_sectors.reset_index()
other_funding = pd.DataFrame({
    'sector': ['Other'],
    'amount_in_crores': [sector_funding.iloc[top_n:].sum()]
})
sector_plot_df = pd.concat([top_sectors_df, other_funding], ignore_index=True)

fig = px.bar(
    sector_plot_df,
    x='sector',
    y='amount_in_crores',
    title=f'Top {top_n} Sectors by Funding',
    labels={'sector': 'Sector', 'amount_in_crores': 'Total Funding (INR Crores)'},
    color='sector'
)
fig.update_layout(xaxis_title="", showlegend=False)
fig.show()

# %% [markdown]
# ### 3.3. Funding Distribution by City and Year (Heatmap)
#
# Where is the funding concentrated geographically?

# %%
top_cities = final_df['city'].value_counts().nlargest(10).index
city_year_funding = final_df[final_df['city'].isin(top_cities)].pivot_table(
    index='city',
    columns='year',
    values='amount_in_crores',
    aggfunc='sum'
).fillna(0)

plt.figure(figsize=(12, 8))
sns.heatmap(
    city_year_funding,
    annot=True,
    fmt=".0f",
    cmap="viridis",
    linewidths=.5,
    cbar_kws={'label': 'Funding (INR Crores)'}
)
plt.title('City vs. Year Funding Heatmap (Top 10 Cities)')
plt.xlabel('Year')
plt.ylabel('City')
plt.show()

# %% [markdown]
# ### 3.4. Funding by Investment Stage
#
# Are investors focusing on early-stage or late-stage deals?

# %%
# Clean up stage names
stage_map = {
    'Seed Round': 'Seed',
    'Seed funding': 'Seed',
    'Pre-series A': 'Pre-Series A'
}
final_df['stage'] = final_df['stage'].replace(stage_map)
top_stages = final_df['stage'].value_counts().nlargest(10).index

stage_funding = final_df[final_df['stage'].isin(top_stages)].groupby('stage')['amount_in_crores'].sum().sort_values(
    ascending=False)

fig = px.bar(
    stage_funding,
    title='Funding by Investment Stage',
    labels={'value': 'Total Funding (INR Crores)', 'stage': 'Stage'},
    color=stage_funding.index
)
fig.update_layout(xaxis_title="", showlegend=False)
fig.show()

# %% [markdown]
# ### 3.5. Top Investors (by Deal Count and Amount)
#
# Who are the most active investors?

# %%
# Explode the investors list to count each one individually
investors_df = final_df.explode('investors')
investors_df['investors'] = investors_df['investors'].str.strip()
investors_df = investors_df[investors_df['investors'] != 'Unknown']
investors_df = investors_df[investors_df['investors'] != '']

# Top 10 by deal count
top_investors_by_count = investors_df['investors'].value_counts().nlargest(10)

fig = px.bar(
    top_investors_by_count,
    orientation='h',
    title='Top 10 Investors by Number of Deals',
    labels={'value': 'Number of Deals', 'index': 'Investor'}
)
fig.update_layout(yaxis={'categoryorder': 'total ascending'})
fig.show()

# %% [markdown]
# ## 4. Save Cleaned Data
#
# Finally, save the processed DataFrame for future use, like in our Streamlit dashboard.

# %%
output_path = '../data/processed/funding_clean.csv'
final_df.to_csv(output_path, index=False)
print(f"Cleaned data saved to {output_path}")