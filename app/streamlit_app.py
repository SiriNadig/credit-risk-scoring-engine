import os
import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import shap
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split


st.set_page_config(page_title="Credit Risk Scoring Engine", layout="wide")


# Paths
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CLEAN_PATH = os.path.join(DATA_DIR, "lending_club_cleaned.csv")


@st.cache_resource
def load_or_create_model():
    """Create a simple model with core features"""
    # Create simple model with core features only
    st.info("Creating simplified model with core features...")
    
    # Load cleaned data
    df = pd.read_csv(CLEAN_PATH)
    
    # Core features that match app inputs
    core_features = ['loan_amnt', 'annual_inc', 'emp_length_clean', 'purpose', 'home_ownership']
    
    # Create loan_to_income_ratio
    df['loan_to_income_ratio'] = df['loan_amnt'] / df['annual_inc'].replace({0: np.nan})
    
    # FICO binning if available
    if 'fico_range_high' in df.columns:
        bins = [0, 580, 670, 740, 800, 900]
        labels = ["Poor", "Fair", "Good", "Very Good", "Exceptional"]
        df['fico_bin'] = pd.cut(df['fico_range_high'], bins=bins, labels=labels, right=False)
    elif 'fico_range_low' in df.columns:
        bins = [0, 580, 670, 740, 800, 900]
        labels = ["Poor", "Fair", "Good", "Very Good", "Exceptional"]
        df['fico_bin'] = pd.cut(df['fico_range_low'], bins=bins, labels=labels, right=False)
    
    # Select features for simple model
    numeric_features = ['loan_amnt', 'annual_inc', 'loan_to_income_ratio', 'emp_length_clean']
    categorical_features = ['purpose', 'home_ownership']
    if 'fico_bin' in df.columns:
        categorical_features.append('fico_bin')
    
    # Build simple preprocessor
    numeric_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler()),
    ])
    
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', OneHotEncoder(handle_unknown='ignore')),
    ])
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numeric_transformer, numeric_features),
            ('cat', categorical_transformer, categorical_features),
        ]
    )
    
    # Prepare target
    target = df['loan_status_binary'].astype(int)
    
    # Fit preprocessor and transform
    X = preprocessor.fit_transform(df[numeric_features + categorical_features])
    y = target.values
    
    # Train simple model - use XGBoost for better SHAP compatibility
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    try:
        from xgboost import XGBClassifier
        # Compute scale_pos_weight for imbalance
        pos = np.sum(y_train == 1)
        neg = np.sum(y_train == 0)
        scale_pos_weight = (neg / max(pos, 1)) if pos > 0 else 1.0
        
        model = XGBClassifier(
            objective="binary:logistic",
            eval_metric="logloss",
            tree_method="hist",
            random_state=42,
            use_label_encoder=False,
            n_jobs=-1,
            scale_pos_weight=scale_pos_weight,
            n_estimators=100,
            max_depth=4,
            learning_rate=0.1
        )
    except ImportError:
        # Fallback to Logistic Regression
        model = LogisticRegression(max_iter=1000, random_state=42)
    
    model.fit(X_train, y_train)
    
    # Get feature names
    feature_names = []
    try:
        feature_names = list(preprocessor.get_feature_names_out())
    except Exception:
        feature_names = numeric_features + categorical_features
    
    # Save simplified artifacts
    joblib.dump(model, os.path.join(os.path.dirname(__file__), "model_simple.pkl"))
    joblib.dump(preprocessor, os.path.join(DATA_DIR, "preprocessor_simple.pkl"))
    with open(os.path.join(DATA_DIR, "feature_names_simple.json"), "w") as f:
        json.dump(feature_names, f)
    
    return model, preprocessor, feature_names


def parse_emp_length(emp_length_value):
    if pd.isna(emp_length_value):
        return np.nan
    s = str(emp_length_value).strip().lower()
    if s in {"n/a", "na", "none", "unknown"}:
        return np.nan
    if "10+" in s:
        return 10.0
    if "< 1" in s or "<1" in s:
        return 0.0
    digits = "".join(ch for ch in s if ch.isdigit())
    return float(digits) if digits else np.nan


def bin_fico(fico_value: float) -> str:
    if pd.isna(fico_value):
        return np.nan
    bins = [0, 580, 670, 740, 800, 900]
    labels = ["Poor", "Fair", "Good", "Very Good", "Exceptional"]
    for i in range(len(bins) - 1):
        if fico_value >= bins[i] and fico_value < bins[i + 1]:
            return labels[i]
    return labels[-1]


def build_input_df(loan_amount: float, annual_income: float, fico_high: float, emp_length_years: float, purpose: str, home_ownership: str) -> pd.DataFrame:
    loan_to_income_ratio = loan_amount / annual_income if annual_income not in (0, None) else np.nan
    fico_bin = bin_fico(fico_high)
    
    data = {
        "loan_amnt": [loan_amount],
        "annual_inc": [annual_income],
        "loan_to_income_ratio": [loan_to_income_ratio],
        "emp_length_clean": [emp_length_years],
        "purpose": [purpose],
        "home_ownership": [home_ownership],
    }
    
    # Add FICO bin if we have a valid value
    if not pd.isna(fico_bin):
        data["fico_bin"] = [fico_bin]
    
    return pd.DataFrame(data)


def score_dataframe(df_raw: pd.DataFrame, model, preprocessor) -> pd.DataFrame:
    # Ensure we have the required features
    required_features = ['loan_amnt', 'annual_inc', 'loan_to_income_ratio', 'emp_length_clean', 'purpose', 'home_ownership']
    
    # Add missing features if needed
    if 'loan_to_income_ratio' not in df_raw.columns and {'loan_amnt', 'annual_inc'}.issubset(df_raw.columns):
        inc = df_raw['annual_inc'].replace({0: np.nan})
        df_raw['loan_to_income_ratio'] = df_raw['loan_amnt'] / inc
    
    if 'emp_length_clean' not in df_raw.columns and 'emp_length' in df_raw.columns:
        df_raw['emp_length_clean'] = df_raw['emp_length'].apply(parse_emp_length)
    
    # Add FICO bin if we have FICO data
    if 'fico_bin' not in df_raw.columns:
        if 'fico_range_high' in df_raw.columns:
            df_raw['fico_bin'] = df_raw['fico_range_high'].apply(bin_fico)
        elif 'fico_range_low' in df_raw.columns:
            df_raw['fico_bin'] = df_raw['fico_range_low'].apply(bin_fico)
    
    # Get the features the preprocessor expects
    try:
        transformers = dict(preprocessor.transformers_)
        num_cols = transformers["num"][2]
        cat_cols = transformers["cat"][2]
        used_cols = list(num_cols) + list(cat_cols)
    except Exception:
        # Fallback to core features
        used_cols = ['loan_amnt', 'annual_inc', 'loan_to_income_ratio', 'emp_length_clean', 'purpose', 'home_ownership']
        if 'fico_bin' in df_raw.columns:
            used_cols.append('fico_bin')
    
    # Ensure all required columns exist
    missing_cols = [col for col in used_cols if col not in df_raw.columns]
    if missing_cols:
        st.error(f"Missing required columns: {missing_cols}")
        return pd.DataFrame({"risk_score": [np.nan] * len(df_raw)})
    
    X = preprocessor.transform(df_raw[used_cols])
    risk = model.predict_proba(X)[:, 1]
    return pd.DataFrame({"risk_score": risk})


def shap_explain_single(df_single: pd.DataFrame, model, preprocessor, feature_names=None):
    try:
        transformers = dict(preprocessor.transformers_)
        num_cols = transformers["num"][2]
        cat_cols = transformers["cat"][2]
        used_cols = list(num_cols) + list(cat_cols)
    except Exception:
        used_cols = ['loan_amnt', 'annual_inc', 'loan_to_income_ratio', 'emp_length_clean', 'purpose', 'home_ownership']
        if 'fico_bin' in df_single.columns:
            used_cols.append('fico_bin')

    X = preprocessor.transform(df_single[used_cols])

    # Create an explainer based on model type
    try:
        if hasattr(model, 'feature_importances_') or 'XGB' in str(type(model)):
            # Tree-based model
            explainer = shap.TreeExplainer(model)
        else:
            # Linear model
            explainer = shap.LinearExplainer(model, X)
    except Exception:
        try:
            explainer = shap.Explainer(model)
        except Exception:
            st.error("Could not create SHAP explainer for this model type")
            return

    sv = explainer(X)
    single_sv = sv[0]

    # Get the actual feature names from the preprocessor
    try:
        actual_feature_names = list(preprocessor.get_feature_names_out())
    except Exception:
        # Fallback feature names
        actual_feature_names = []
        for i, col in enumerate(used_cols):
            if col in ['loan_amnt', 'annual_inc', 'loan_to_income_ratio', 'emp_length_clean']:
                actual_feature_names.append(f'num__{col}')
            elif col == 'purpose':
                # Add purpose categories
                for purpose in ['debt_consolidation', 'credit_card', 'home_improvement', 'major_purchase', 'car', 'small_business', 'medical', 'moving', 'vacation', 'house', 'other']:
                    actual_feature_names.append(f'cat__purpose_{purpose}')
            elif col == 'home_ownership':
                # Add home ownership categories
                for home in ['RENT', 'MORTGAGE', 'OWN', 'OTHER']:
                    actual_feature_names.append(f'cat__home_ownership_{home}')
            elif col == 'fico_bin':
                # Add FICO categories
                for fico in ['Poor', 'Fair', 'Good', 'Very Good', 'Exceptional']:
                    actual_feature_names.append(f'cat__fico_bin_{fico}')

    # Create readable feature names mapping
    feature_name_mapping = {
        'num__loan_amnt': 'Loan Amount',
        'num__annual_inc': 'Annual Income', 
        'num__loan_to_income_ratio': 'Loan-to-Income Ratio',
        'num__emp_length_clean': 'Employment Length (Years)',
        'cat__purpose_debt_consolidation': 'Purpose: Debt Consolidation',
        'cat__purpose_credit_card': 'Purpose: Credit Card',
        'cat__purpose_home_improvement': 'Purpose: Home Improvement',
        'cat__purpose_major_purchase': 'Purpose: Major Purchase',
        'cat__purpose_car': 'Purpose: Car',
        'cat__purpose_small_business': 'Purpose: Small Business',
        'cat__purpose_medical': 'Purpose: Medical',
        'cat__purpose_moving': 'Purpose: Moving',
        'cat__purpose_vacation': 'Purpose: Vacation',
        'cat__purpose_house': 'Purpose: House',
        'cat__purpose_other': 'Purpose: Other',
        'cat__home_ownership_RENT': 'Home: Rent',
        'cat__home_ownership_MORTGAGE': 'Home: Mortgage',
        'cat__home_ownership_OWN': 'Home: Own',
        'cat__home_ownership_OTHER': 'Home: Other',
        'cat__fico_bin_Poor': 'Credit: Poor',
        'cat__fico_bin_Fair': 'Credit: Fair', 
        'cat__fico_bin_Good': 'Credit: Good',
        'cat__fico_bin_Very Good': 'Credit: Very Good',
        'cat__fico_bin_Exceptional': 'Credit: Exceptional'
    }

    # Get SHAP values and map to readable names
    values = single_sv.values
    names = actual_feature_names[:len(values)] if len(actual_feature_names) >= len(values) else [f"Feature {i}" for i in range(len(values))]
    
    # Map to readable names
    readable_names = []
    for name in names:
        readable_name = feature_name_mapping.get(name, name)
        readable_names.append(readable_name)
    
    # Sort by absolute SHAP values and take top 8
    abs_values = np.abs(values)
    top_indices = np.argsort(abs_values)[::-1][:8]
    
    # Check if all values are very small (near zero)
    if np.max(abs_values) < 1e-6:
        st.warning("SHAP values are very small. This might indicate the model needs more training data or the features aren't strongly predictive.")
        # Show a simple feature importance instead
        st.markdown("**Feature Importance (based on model coefficients):**")
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importances = np.abs(model.coef_[0])
        else:
            importances = np.ones(len(values))
        
        # Create simple importance plot
        fig, ax = plt.subplots(figsize=(8, 5))
        top_imp_indices = np.argsort(importances)[::-1][:8]
        y_pos = range(len(top_imp_indices))
        
        ax.barh(y_pos, importances[top_imp_indices], alpha=0.7, color='skyblue')
        ax.set_yticks(y_pos)
        ax.set_yticklabels([readable_names[i] for i in top_imp_indices], fontsize=9)
        ax.set_xlabel('Feature Importance', fontsize=10)
        ax.set_title('Top Features by Importance', fontsize=12, pad=20)
        plt.tight_layout()
        st.pyplot(fig, use_container_width=False)
        return
    
    # Create horizontal bar plot
    fig, ax = plt.subplots(figsize=(8, 5))
    y_pos = range(len(top_indices))
    colors = ['red' if values[i] > 0 else 'blue' for i in top_indices]
    
    ax.barh(y_pos, values[top_indices], color=colors, alpha=0.7)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([readable_names[i] for i in top_indices], fontsize=9)
    ax.set_xlabel('SHAP Value (Impact on Risk)', fontsize=10)
    ax.set_title('Top Features Affecting Prediction', fontsize=12, pad=20)
    
    # Add value labels on bars
    for i, (pos, val) in enumerate(zip(y_pos, values[top_indices])):
        ax.text(val + (0.001 if val > 0 else -0.001), pos, f'{val:.4f}', 
                va='center', ha='left' if val > 0 else 'right', fontsize=8)
    
    plt.tight_layout()
    st.pyplot(fig, use_container_width=False)


def main():
    st.title("Credit Risk Scoring Engine")
    st.write("Predict default risk for LendingClub-style loan applications and explain with SHAP.")

    model, preprocessor, feature_names = load_or_create_model()

    tab1, tab2 = st.tabs(["Single Applicant", "Batch Scoring (CSV)"])

    with tab1:
        st.subheader("Applicant Details")
        col1, col2, col3 = st.columns(3)
        with col1:
            loan_amount = st.number_input("Loan Amount ($)", min_value=500.0, max_value=100000.0, value=10000.0, step=500.0)
            emp_length_years = st.number_input("Employment Length (years)", min_value=0.0, max_value=40.0, value=5.0, step=1.0)
        with col2:
            annual_income = st.number_input("Annual Income ($)", min_value=1000.0, max_value=1000000.0, value=60000.0, step=1000.0)
            fico_high = st.number_input("Credit Score (FICO high)", min_value=300.0, max_value=900.0, value=700.0, step=1.0)
        with col3:
            purpose = st.selectbox(
                "Purpose",
                options=[
                    "debt_consolidation", "credit_card", "home_improvement", "major_purchase",
                    "car", "small_business", "medical", "moving", "vacation", "house", "other"
                ],
                index=0,
            )
            home_ownership = st.selectbox("Home Ownership", options=["RENT", "MORTGAGE", "OWN", "OTHER"], index=0)

        if st.button("Score Applicant", type="primary"):
            df_in = build_input_df(loan_amount, annual_income, fico_high, emp_length_years, purpose, home_ownership)
            scores = score_dataframe(df_in, model, preprocessor)
            risk = float(scores.iloc[0, 0])
            decision = "Rejected" if risk >= 0.5 else "Approved"
            st.metric("Predicted Default Risk", f"{risk:.3f}", help="Probability of default (1 = Charged Off)")
            st.success(f"Decision: {decision}")

            st.markdown("### Feature Impact Explanation")
            st.markdown("""
            **What this chart shows:** Each bar represents how much a specific feature contributed to the risk prediction.
            - **Red bars (positive values):** Increase the risk of default
            - **Blue bars (negative values):** Decrease the risk of default
            - **Bar length:** Shows the magnitude of the feature's impact
            """)
            
            shap_explain_single(df_in, model, preprocessor, feature_names)

    with tab2:
        st.subheader("Batch Scoring")
        st.write("Upload a CSV with columns including: loan_amnt, annual_inc, emp_length or emp_length_clean, purpose, home_ownership, and optionally fico_range_high (or fico_range_low).")
        file = st.file_uploader("Upload CSV", type=["csv"])
        if file is not None:
            df_batch = pd.read_csv(file)
            scores = score_dataframe(df_batch.copy(), model, preprocessor)
            out = df_batch.copy()
            out["risk_score"] = scores["risk_score"]
            out["decision"] = np.where(out["risk_score"] >= 0.5, "Rejected", "Approved")
            st.dataframe(out.head(50))
            csv = out.to_csv(index=False).encode("utf-8")
            st.download_button("Download Scored CSV", data=csv, file_name="scored_applicants.csv", mime="text/csv")


if __name__ == "__main__":
    main()


