# Data Setup Guide

This guide explains how to set up the data and regenerate models for the Credit Risk Scoring Engine.

## 📊 Data Files

The following large files are not included in the repository due to size constraints:

### Original Dataset
- `data/accepted_2007_to_2018Q4.csv` (1.6GB) - Original Lending Club dataset
- **Source**: Download from [Kaggle - Lending Club Dataset](https://www.kaggle.com/datasets/wordsforthewise/lending-club)

### Processed Data Files
- `data/loan_sample.csv` (35MB) - 50,000 row sample
- `data/lending_club_cleaned.csv` (15MB) - Cleaned dataset
- `data/X.pkl` (26MB) - Feature matrix
- `data/y.pkl` - Target variable
- `data/X_test.pkl` - Test features
- `data/y_test.pkl` - Test targets
- `data/preprocessor.pkl` - Scikit-learn preprocessor
- `data/preprocessor_simple.pkl` - Simplified preprocessor

### Model Files
- `app/model.pkl` - Trained XGBoost model
- `app/model_simple.pkl` - Simplified model for Streamlit app

## 🚀 Quick Setup

### Option 1: Use Sample Data (Recommended for Testing)

The repository includes a small sample file for testing:
- `sample_batch_scoring.csv` - 20 sample loan applications

You can test the pipeline immediately:
```bash
python batch_score_to_postgres.py --dry-run sample_batch_scoring.csv
```

### Option 2: Regenerate All Data and Models

1. **Download the original dataset**:
   ```bash
   # Download from Kaggle (requires kaggle CLI)
   kaggle datasets download -d wordsforthewise/lending-club
   unzip lending-club.zip
   mv accepted_2007_to_2018Q4.csv data/
   ```

2. **Run the Jupyter notebooks** to regenerate all data:
   ```bash
   # Execute notebooks in order
   jupyter nbconvert --to notebook --execute notebooks/01_eda_cleaning_lendingclub.ipynb --inplace
   jupyter nbconvert --to notebook --execute notebooks/02_feature_engineering.ipynb --inplace
   jupyter nbconvert --to notebook --execute notebooks/03_model_training.ipynb --inplace
   jupyter nbconvert --to notebook --execute notebooks/04_model_explainability.ipynb --inplace
   ```

3. **Start the Streamlit app** to generate the simplified model:
   ```bash
   streamlit run app/streamlit_app.py
   ```

## 📁 File Structure After Setup

```
credit-risk-scoring-engine/
├── data/
│   ├── accepted_2007_to_2018Q4.csv  # Original dataset (1.6GB)
│   ├── loan_sample.csv              # 50K sample
│   ├── lending_club_cleaned.csv     # Cleaned data
│   ├── X.pkl                        # Feature matrix
│   ├── y.pkl                        # Target variable
│   ├── X_test.pkl                   # Test features
│   ├── y_test.pkl                   # Test targets
│   ├── preprocessor.pkl             # Full preprocessor
│   ├── preprocessor_simple.pkl      # Simple preprocessor
│   └── sample_batch_scoring.csv     # Sample for testing
├── app/
│   ├── model.pkl                    # Full model
│   ├── model_simple.pkl             # Simple model
│   └── streamlit_app.py
└── notebooks/
    ├── 01_eda_cleaning_lendingclub.ipynb
    ├── 02_feature_engineering.ipynb
    ├── 03_model_training.ipynb
    └── 04_model_explainability.ipynb
```

## 🔧 Alternative: Use Your Own Data

You can use your own loan application data by creating a CSV file with these columns:

```csv
loan_amnt,annual_inc,emp_length,purpose,home_ownership,fico_range_high
5000,45000,2 years,debt_consolidation,RENT,720
15000,75000,5 years,credit_card,MORTGAGE,780
```

Required columns:
- `loan_amnt`: Loan amount (numeric)
- `annual_inc`: Annual income (numeric)
- `emp_length`: Employment length (string)
- `purpose`: Loan purpose (string)
- `home_ownership`: Home ownership (string)

Optional columns:
- `fico_range_high`: FICO credit score (numeric)

## 📝 Notes

- **Large files are excluded** from Git to keep the repository size manageable
- **Models can be regenerated** by running the notebooks
- **Sample data is included** for immediate testing
- **Virtual environments** should be created locally using `pip install -r requirements.txt`

## 🆘 Troubleshooting

If you encounter issues:

1. **Check file paths**: Ensure the original dataset is in `data/accepted_2007_to_2018Q4.csv`
2. **Verify dependencies**: Run `pip install -r requirements.txt`
3. **Check permissions**: Ensure write permissions in the data directory
4. **Memory issues**: The original dataset requires ~2GB RAM to process

## 📞 Support

For issues with data setup:
1. Check the notebook error messages
2. Verify the original dataset format
3. Ensure all dependencies are installed
4. Check available disk space (need ~3GB for full setup)
