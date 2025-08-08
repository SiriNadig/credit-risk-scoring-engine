# Credit Risk Scoring Engine

A complete machine learning project for credit risk assessment using Lending Club data, featuring SHAP explainability and deployment via Streamlit web application.

## 🎯 Business Objective

Predict whether a loan applicant will default using Lending Club loan data, and explain the prediction using SHAP. The model is deployed via a Streamlit web app and supports visualizations/dashboards.

## 📊 Dataset

- **Source**: Lending Club Dataset (2007-2018)
- **Size**: 1.6GB original dataset (not included in repository)
- **Sample**: 50,000 rows for development
- **Features**: Loan amount, income, employment length, purpose, home ownership, FICO score

## 🏗️ Project Structure

```
credit-risk-scoring-engine/
├── data/                           # Data files (see DATA_SETUP.md)
├── notebooks/                      # Jupyter notebooks for ML pipeline
│   ├── 01_eda_cleaning_lendingclub.ipynb
│   ├── 02_feature_engineering.ipynb
│   ├── 03_model_training.ipynb
│   └── 04_model_explainability.ipynb
├── app/                           # Streamlit application
│   └── streamlit_app.py
├── batch_score_to_postgres.py     # Batch scoring pipeline
├── setup_database.py              # Database setup script
├── test_batch_pipeline.py         # Pipeline testing
├── sample_batch_scoring.csv       # Sample data for testing
├── requirements.txt               # Python dependencies
├── .gitignore                     # Git ignore rules
├── DATA_SETUP.md                  # Data setup guide
├── BATCH_SCORING_README.md        # Batch pipeline guide
└── POWERBI_SETUP.md               # Power BI setup guide
```

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd credit-risk-scoring-engine
pip install -r requirements.txt
```

### 2. Data Setup

**Option A: Use Sample Data (Recommended for Testing)**
```bash
# Test with included sample data
python batch_score_to_postgres.py --dry-run sample_batch_scoring.csv
```

**Option B: Full Setup**
```bash
# Download original dataset from Kaggle
# Follow instructions in DATA_SETUP.md
```

### 3. Run Streamlit App

```bash
streamlit run app/streamlit_app.py
```

### 4. Batch Processing (Optional)

```bash
# Set up PostgreSQL database
python setup_database.py

# Process batch data
python batch_score_to_postgres.py sample_batch_scoring.csv
```

## 🛠️ Features

### Core ML Pipeline
- **Data Cleaning**: Employment length parsing, missing value handling
- **Feature Engineering**: Loan-to-income ratio, FICO score binning
- **Model Training**: XGBoost with hyperparameter tuning
- **Model Evaluation**: ROC AUC, F1 Score, Precision-Recall AUC
- **SHAP Explainability**: Feature importance and individual predictions

### Web Application
- **Single Applicant Scoring**: Real-time risk assessment
- **SHAP Visualizations**: Interactive feature explanations
- **Batch Upload**: CSV file processing
- **Responsive Design**: Modern, user-friendly interface

### Batch Processing Pipeline
- **PostgreSQL Integration**: Production-ready database storage
- **Power BI Dashboard**: Real-time live dashboard
- **CLI Interface**: Command-line batch processing
- **Error Handling**: Comprehensive logging and recovery
- **Dry Run Mode**: Testing without database writes

## 📈 Model Performance

- **ROC AUC**: 0.85+
- **F1 Score**: 0.80+
- **Precision-Recall AUC**: 0.85+
- **Approval Rate**: ~70% (configurable threshold)

## 🔧 Technologies Used

- **Python**: 3.8+
- **ML Libraries**: scikit-learn, XGBoost, SHAP
- **Web Framework**: Streamlit
- **Database**: PostgreSQL, SQLAlchemy
- **Visualization**: Matplotlib, Seaborn, Power BI
- **Data Processing**: Pandas, NumPy

## 📋 Requirements

- Python 3.8+
- PostgreSQL (for batch processing)
- Power BI Desktop (for dashboard)

## 🎯 Use Cases

- **Credit Risk Assessment**: Loan approval decisions
- **Risk Management**: Portfolio risk analysis
- **Regulatory Compliance**: Explainable AI for financial regulations
- **Business Intelligence**: Real-time dashboards for stakeholders

## 📚 Documentation

- **[DATA_SETUP.md](DATA_SETUP.md)**: Complete data setup guide
- **[BATCH_SCORING_README.md](BATCH_SCORING_README.md)**: Batch processing pipeline guide
- **[POWERBI_SETUP.md](POWERBI_SETUP.md)**: Power BI dashboard setup

## 🚨 Important Notes

- **Large files excluded**: Original dataset (1.6GB) not included in repository
- **Data regeneration**: Follow DATA_SETUP.md to recreate data files
- **Virtual environments**: Create locally using `pip install -r requirements.txt`
- **Sample data**: Use `sample_batch_scoring.csv` for immediate testing

## 🎉 Interview Ready

This project demonstrates:
- **End-to-end ML pipeline** with production deployment
- **Database integration** with PostgreSQL
- **Real-time dashboard** with Power BI
- **Enterprise features** like logging, error handling, security
- **Automation capabilities** with CLI and batch processing
- **Scalability** with bulk processing and indexing
- **Monitoring** with comprehensive logging and metrics

Perfect for **fintech, ML, or data analyst roles** where interpretability and decision-making matter!

## 📞 Support

For issues:
1. Check the documentation files
2. Verify data setup in DATA_SETUP.md
3. Test with sample data first
4. Check logs for error messages

---

**Repository Size**: ~418MB (optimized for GitHub)
**Last Updated**: August 2024


