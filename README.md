# Vancouver Sun Run 2026 Analysis

## Project Overview

This project analyzes the **Vancouver Sun Run 2026** 10K race results dataset.

The goal is to build a **presentational Jupyter notebook** first, then later turn the work into an interactive **Streamlit app** where users can explore race performance, compare themselves against the field, and understand what it takes to be competitive in this race.

This is **not** intended to be a raw exploratory notebook only. The notebook should be structured like a polished analytics story, with clear sections, visualizations, insights, and lightweight machine learning components.

---

## Dataset Context

The dataset contains individual runner results for the **2026 Vancouver Sun Run**.

Known columns include:

- `Final Place`
- `Gun Time`
- `Chip Time`
- `KM`
- `Bib No.`
- `Participant Name`
- `City`
- `Prov\CTRY`
- `Place in Sex`
- `Place in Category`

Notes:

- `KM` is always **10**
- Use **Chip Time** as the primary performance metric
- `Gun Time` can be ignored for analysis unless needed for validation
- `Place in Sex` = rank within sex only
- `Place in Category` = rank within gender + age category, for example `1/4360 M30-34`

---

## Main Objective

Build a presentational analytics project that answers:

- What does overall performance look like in Vancouver Sun Run 2026?
- What pace or finish time is needed to reach certain percentile levels?
- How does performance vary across gender and age categories?
- Are there natural runner segments in the dataset?
- Can we classify runners into performance tiers?

The project should later support a Streamlit app where a user can input a finish time, gender, and age group to see where they stand.

---

## Project Scope

### Phase 1: Jupyter Notebook
Create a clean, presentation-style notebook with:

1. Data cleaning
2. Feature engineering
3. Exploratory data analysis
4. Performance benchmark analysis
5. Classification model
6. Clustering model
7. Summary insights

### Phase 2: Streamlit App
Use the notebook output and logic as the basis for a future interactive app.

---

## Data Preparation Requirements

### Cleaning
- Parse `Chip Time` into numeric seconds
- Parse `Pace` into numeric seconds per km if available
- Standardize text fields where needed
- Confirm `KM = 10` across all rows

### Feature Engineering
Create these fields where possible:

- `chip_time_sec`
- `chip_time_min`
- `pace_sec_per_km`
- `gender`
- `age_group`
- `sex_rank`
- `sex_total`
- `sex_rank_pct`
- `category_rank`
- `category_total`
- `category_rank_pct`
- `performance_percentile`

### Parsing Rules
#### `Place in Sex`
Example:
- `1/23019`

Parse into:
- `sex_rank = 1`
- `sex_total = 23019`

#### `Place in Category`
Example:
- `1/4360 M30-34`

Parse into:
- `category_rank = 1`
- `category_total = 4360`
- `category_label = M30-34`
- `gender = M`
- `age_group = 30-34`

---

## Analytical Questions to Answer

### Overall Performance
- What is the distribution of chip time and pace?
- What is the median chip time?
- What pace corresponds to top 1%, 5%, 10%, 25%, and 50%?

### Ranking Benchmarks
- What finish time is needed for top 100, top 500, top 1000?
- What pace is needed to be considered competitive?

### Gender and Age Group
- Which age groups are fastest on average?
- How does performance vary by gender?
- What does the pace distribution look like by age group and gender?

### Category Competitiveness
- Which categories are the most competitive?
- What pace is needed to place in the top 10% of a category?

### Personal Benchmarking
- If a runner finishes in a given time, what percentile are they in?
- How might they rank in their age/gender category?

---

## Machine Learning Scope

Do **not** use regression for this project.

### 1. Classification
Build a classification model to predict runner performance tier.

Suggested labels:
- `Elite` = top 5%
- `Competitive` = top 5% to 20%
- `Recreational` = remaining runners

Possible features:
- `gender`
- `age_group`
- `category_total`

Suggested models:
- Logistic Regression
- Random Forest Classifier

Expected outputs:
- classification report
- confusion matrix
- feature importance if applicable

Goal:
- Explain which features are most associated with higher performance tiers

### 2. Clustering
Build a clustering model to identify natural runner segments.

Suggested features:
- `chip_time_sec`
- `pace_sec_per_km`
- `performance_percentile`

Suggested model:
- K-Means

Expected outputs:
- cluster assignments
- cluster summary table
- 2D visualization if possible
- interpretation of each cluster

Goal:
- Identify distinct runner groups such as elite, competitive, and casual runners

---

## Notebook Style Requirements

This should be a **presentational notebook**, not a messy scratch notebook.

Requirements:
- Clear markdown section headers
- Short interpretation after each chart
- Focus on storytelling and insights
- Avoid excessive charts with no purpose
- Keep the notebook organized and polished

Suggested narrative flow:

1. Introduction
2. Dataset overview
3. Data cleaning and feature engineering
4. Performance distribution
5. Benchmark and percentile analysis
6. Gender and age-group analysis
7. Classification model
8. Clustering model
9. Practical insights and conclusion

---

## Visualization Suggestions

Prioritize high-value charts such as:

- Histogram of chip time
- Histogram of pace
- Percentile curve of finish time or pace
- Boxplot of pace by age group
- Comparison plots by gender
- Category competitiveness chart
- Cluster scatter plot
- Confusion matrix for classification

Each chart should answer a clear question.

---

## Streamlit App Direction

The notebook should later support a Streamlit app with pages like:

### Page 1: Overview
- race summary
- median time
- percentile benchmarks

### Page 2: Where Do I Stand?
User inputs:
- finish time
- gender
- age group

Outputs:
- estimated percentile
- estimated sex rank
- estimated category rank
- comparable benchmark runners

### Page 3: Demographic Insights
- age group comparison
- gender comparison
- category competitiveness

### Page 4: ML Insights
- classification summary
- cluster summary

---

## Technical Expectations

Use Python in Jupyter Notebook.

Suggested libraries:
- pandas
- numpy
- matplotlib
- scikit-learn
- seaborn only if necessary, but clean matplotlib is preferred

Code should be:
- readable
- modular where appropriate
- well-commented for key transformations
- easy to migrate later into Streamlit

## Environment Setup

This repo uses a small Python environment centered on:

- `pandas`
- `numpy`
- `jupyterlab`
- `ipykernel`
- `matplotlib`
- `scikit-learn`
- `streamlit`
- `seaborn`

Install dependencies with:

```bash
python3 -m pip install -r requirements.txt
```

The raw dataset is the fixed-width text file `SunRun2026.TXT`.

Reusable parsing helpers live under `src/sunrun/`, and a quick validation script is available at:

```bash
python3 scripts/validate_dataset.py
```

The first notebook scaffold lives at `notebooks/sunrun_2026_analysis.ipynb` and is designed to use the shared helpers in `src/sunrun/` rather than duplicating parsing logic in notebook cells.

A second notebook, `notebooks/sunrun_2026_ml.ipynb`, covers the classification and clustering portion of the project using the same shared loader and benchmark/modeling helpers.

A third notebook, `notebooks/sunrun_2026_benchmarking.ipynb`, focuses on runner-facing percentile, rank, and demographic benchmark lookups that can later map cleanly into a Streamlit `Where Do I Stand?` page.

## Streamlit App

The app entrypoint is `streamlit_app.py`, with supporting pages under `pages/`.

Run it locally with:

```bash
.venv/bin/streamlit run streamlit_app.py
```

---

## Deliverables

### Required
- one polished Jupyter notebook
- clean preprocessing steps
- EDA with clear insights
- one classification model
- one clustering model

### Nice to Have
- reusable helper functions
- exported cleaned dataset
- saved charts
- notebook sections designed to be portable into Streamlit

---

## Key Principle

This project should feel like:

**raw race results transformed into a useful decision-support and benchmarking tool for runners**

The emphasis is not just on analysis, but on making the insights understandable and useful.

---
