# Exploratory Data Analysis of Indian Startup Funding (2015-2021)

This project performs a comprehensive Exploratory Data Analysis (EDA) on the funding received by Indian startups from 2018 to 2021. The goal is to uncover trends, identify key players, and understand the dynamics of the Indian startup ecosystem.

## 🚀 Live Demo

[**Click here to view the live dashboard!**](https://krishshah1519-funding-data-analysis-appstreamlit-app-vyu2ek.streamlit.app/)

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Dataset](#dataset)
- [Project Structure](#project-structure)
- [Data Cleaning and Preprocessing](#data-cleaning-and-preprocessing)
- [Key Insights](#key-insights)
- [How to Run](#how-to-run)

## Project Overview

This repository contains a Jupyter notebook with the full EDA, a cleaned dataset, an insights report, and an interactive Streamlit dashboard for exploring the data.

## Dataset

The dataset used is **"Startups Funding Dataset – 2015-2021"** from Kaggle.

-   **Source:** [Kaggle Dataset Link](https://www.kaggle.com/datasets/thedevastator/startup-funding-from-2015-to-2021)
-   **Download Instructions:**
    1.  Navigate to the Kaggle dataset page.
    2.  Click "Download" and save the `.zip` file.
    3.  Unzip the file and place the raw CSVs into the `data/raw/` directory of this project.

## Project Structure
startup-funding-eda/
├── data/
│   ├── raw/          # Raw CSV files from Kaggle
│   └── processed/    # Cleaned dataset (funding_clean.csv)
├── notebooks/
│   └── 01_eda_funding.ipynb # Main Jupyter notebook for analysis
├── src/              # (Optional) For modular Python scripts
├── reports/
│   └── funding_story.md # Markdown report with key insights
├── app/
│   └── streamlit_app.py # Code for the interactive dashboard
├── requirements.txt
└── README.md

## Data Cleaning and Preprocessing

The raw data required significant cleaning. The 80/20 of the effort was focused on:

1.  **Funding Amount Normalization:** A robust function was created to parse and convert amounts from various formats (USD, INR Crores, INR Lakhs, with commas and text) into a single, standardized column: `amount_in_crores`. A static exchange rate of `1 USD = 75 INR` was used.
2.  **Date Parsing:** The `Date` column was converted to a proper datetime format, from which `Year`, `Month`, and `Quarter` were extracted.
3.  **Categorical Standardization:**
    -   **City:** Variations like "Bangalore" and "Gurgaon" were mapped to their standard modern counterparts ("Bengaluru", "Delhi-NCR").
    -   **Sector:** Similar sector names like "Edtech" and "Edutech" were unified.
4.  **Handling Missing Values:** Rows with critical missing information (like funding amount or sector) were dropped to ensure the quality of the analysis.
5.  **Investor Splitting:** The `Investors` column was split from a single string into a list of individual investors to allow for proper aggregation.

## Key Insights

-   **Funding Peak in 2021:** Investment in Indian startups saw explosive growth in 2021.
-   **Sector Dominance:** Fin-Tech and E-commerce are the most heavily funded sectors.
-   **Geographical Concentration:** Funding is overwhelmingly concentrated in Bengaluru and Delhi-NCR.
-   **Late-Stage Round Impact:** While early-stage deals are frequent, large, late-stage funding rounds drive the total investment volume.

## How to Run

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd startup-funding-eda
    ```
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Place data:** Ensure the raw CSV files are in the `data/raw/` folder.

4.  **Run the EDA Notebook:**
    Open and run the cells in `notebooks/01_eda_funding.ipynb` using Jupyter Lab or Jupyter Notebook. This will generate the cleaned dataset in `data/processed/`.

5.  **Launch the Streamlit Dashboard:**
    ```bash
    streamlit run app/streamlit_app.py
    ```
