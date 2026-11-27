# MavenTech – Executive Sales Dashboard

An interactive Business Intelligence dashboard designed to analyze B2B sales pipeline performance, deal outcomes, revenue, products, and regional performance.

Built using Python, Pandas, Streamlit, and Plotly.

## 1. Project Overview

The main goal of this project is to transform raw CRM sales data into meaningful business insights that support better sales decisions.

The dashboard allows users to monitor sales performance, explore opportunities, compare regional results, and identify the best-performing products through interactive filters and visualizations.

## 2. Dataset Description

**Source:** Maven Analytics – CRM Sales Opportunities Dataset.

The project uses five CSV files:

| File | Description | Records |
|---|---|---:|
| sales_pipeline.csv | Sales opportunities and deal outcomes | 8,800 |
| accounts.csv | Company and customer information | 85 |
| products.csv | Product details and prices | 7 |
| sales_teams.csv | Sales agents, managers, and regions | 35 |
| data_dictionary.csv | Dataset field descriptions | 21 |

The five datasets were cleaned and joined to create a unified dashboard dataset containing 8,800 opportunities and 18 columns.

## 3. Data Cleaning and Preparation

The data preparation process included:

- Inspecting dataset structure and data types.
- Checking missing values and duplicate records.
- Removing unnecessary spaces from text fields.
- Standardizing inconsistent product names.
- Correcting spelling inconsistencies in sector and country values.
- Converting date columns into datetime format.
- Handling missing account information without deleting valid sales records.
- Merging related datasets using Pandas.

**Important:** Missing close dates and close values for open opportunities are preserved because these records have not yet been closed. The original dataset does not contain a profit or cost measure, so the dashboard reports Won Revenue rather than Profit.

## 4. Dashboard Features

### Interactive Sidebar Filters

- Engagement Date Range
- Regional Office
- Product
- Industry / Sector
- Deal Stage
- Win Rate Target

An additional option allows users to include opportunities with missing engagement dates.

### Executive KPI Cards

1. Total Opportunities
2. Won Revenue
3. Win Rate
4. Average Won Deal
5. Open Opportunities

### Interactive Plotly Visualizations

1. Monthly Won Revenue Trend
2. Won Revenue by Product
3. Product Price vs. Actual Won Deal Value
4. Win Rate by Regional Office

### Automated Business Insights

The dashboard automatically identifies:

- Whether the current Win Rate meets the selected target.
- The product generating the highest Won Revenue.
- The regional office with the lowest Win Rate among regions with at least 10 closed deals.

### Data Export

Users can download filtered opportunities as a CSV file and preview filtered records directly in the dashboard.

## 5. Key Business Findings

Based on the complete dataset before applying filters:

- Total Opportunities: 8,800
- Won Deals: 4,238
- Lost Deals: 2,473
- Open Opportunities: 2,089
- Overall Win Rate: 63.15%
- Total Won Revenue: $10,005,534
- Top Product by Won Revenue: GTX Pro ($3,510,578)
- Lowest Regional Win Rate: Central (62.6%)

## 6. Business Recommendations

1. **Improve Central Region Performance:** Review sales processes and identify opportunities to improve conversion rates in the Central region, which has the lowest observed regional Win Rate.

2. **Focus on High-Revenue Products:** Analyze the successful sales strategies behind GTX Pro, the leading product by Won Revenue, and evaluate opportunities to strengthen its sales performance.

3. **Monitor Open Opportunities:** Improve pipeline monitoring and follow-up for the 2,089 opportunities currently in Prospecting or Engaging stages.

These recommendations are based on sales revenue and deal outcomes. Profitability cannot be determined without cost data.

## 7. Technology Stack

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- Statsmodels
- Git and GitHub

## 8. Project Structure

```text
MavenTech_BI_Project/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── app.py
├── data_cleaning.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 9. How to Run the Project Locally

Install the required libraries:

```bash
python -m pip install -r requirements.txt
```

Prepare the cleaned datasets:

```bash
python data_cleaning.py
```

Run the Streamlit dashboard:

```bash
python -m streamlit run app.py
```


## 10. Live Dashboard

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://maventech-executive-sales-dashboard-ijqptjfwlu6mcmmhpgwz2q.streamlit.app/)

**Live Application:**  
https://maventech-executive-sales-dashboard-ijqptjfwlu6mcmmhpgwz2q.streamlit.app/

## 11. GitHub Repository

https://github.com/rowanelsayed255-coder/maventech-executive-sales-dashboard


## 12. Dashboard Screenshots

### Executive Dashboard Overview
![Dashboard Overview](screenshots/dashboard-overview.png)

### 1. Monthly Won Revenue Trend
![Monthly Revenue Trend](screenshots/chart-1-monthly-revenue.png)

### 2. Won Revenue by Product
![Revenue by Product](screenshots/chart-2-product-revenue.png)

### 3. Product Price vs Actual Deal Value
![Product Price vs Deal Value](screenshots/chart-3-price-deal.png)

### 4. Win Rate by Regional Office
![Win Rate by Region](screenshots/chart-4-regional-win-rate.png)

### Automated Business Insights and Data Export
![Business Insights](screenshots/dashboard-insights.png)
