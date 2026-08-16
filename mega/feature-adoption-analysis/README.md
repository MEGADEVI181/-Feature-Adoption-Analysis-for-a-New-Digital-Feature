# Feature Adoption Analysis for a New Digital Feature

Professional mini-project demonstrating feature adoption analytics with Streamlit, Plotly and Pandas.

Quick start

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

2. Generate the synthetic dataset (5,000+ rows):

```bash
python src/data_generation.py --rows 5000
```

3. Run the Streamlit app:

```bash
streamlit run app.py
```

Project structure

```
feature-adoption-analysis/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── feature_adoption_data.csv  # generated
├── src/
│   ├── data_generation.py
│   ├── data_cleaning.py
│   ├── analytics.py
│   ├── statistics.py
│   └── visualizations.py
└── assets/
    └── logo.svg
```

Notes

- The generated dataset is realistic and internally consistent.
- The dashboard supports filtering and interactive Plotly charts.
- All analysis distinguishes association from causation.
