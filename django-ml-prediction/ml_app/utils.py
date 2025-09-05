import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LinearRegression, LogisticRegression, Lasso, Ridge
from sklearn.preprocessing import PolynomialFeatures
from sklearn.ensemble import AdaBoostClassifier, AdaBoostRegressor, GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, mean_squared_error, r2_score, mean_absolute_error
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import plotly.graph_objects as go
import plotly.express as px
from plotly.offline import plot
import plotly

def load_data(file_path):
    """Load CSV or XLSX file"""
    if file_path.endswith('.csv'):
        return pd.read_csv(file_path)
    elif file_path.endswith(('.xlsx', '.xls')):
        return pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format")

def analyze_data_quality(df):
    """Analyze data quality - missing values and duplicates"""
    missing_values = df.isnull().sum().sum()
    duplicate_rows = df.duplicated().sum()
    total_rows = len(df)
    total_columns = len(df.columns)
    
    return {
        'missing_values': missing_values,
        'duplicate_rows': duplicate_rows,
        'total_rows': total_rows,
        'total_columns': total_columns,
        'missing_by_column': df.isnull().sum().to_dict()
    }

def clean_data(df, missing_strategy='drop', drop_duplicates=True):
    """Clean data based on user preferences"""
    df_cleaned = df.copy()
    
    # Handle duplicates
    if drop_duplicates:
        df_cleaned = df_cleaned.drop_duplicates()
    
    # Handle missing values
    if missing_strategy == 'drop':
        df_cleaned = df_cleaned.dropna()
    elif missing_strategy == 'mean':
        numeric_columns = df_cleaned.select_dtypes(include=[np.number]).columns
        df_cleaned[numeric_columns] = df_cleaned[numeric_columns].fillna(df_cleaned[numeric_columns].mean())
    elif missing_strategy == 'median':
        numeric_columns = df_cleaned.select_dtypes(include=[np.number]).columns
        df_cleaned[numeric_columns] = df_cleaned[numeric_columns].fillna(df_cleaned[numeric_columns].median())
    elif missing_strategy == 'mode':
        for column in df_cleaned.columns:
            df_cleaned[column] = df_cleaned[column].fillna(df_cleaned[column].mode()[0] if not df_cleaned[column].mode().empty else df_cleaned[column])
    
    return df_cleaned

def get_suitable_columns(df, task_type):
    """Get suitable columns for regression or classification"""
    if task_type == 'regression':
        # Return numeric columns for regression
        return df.select_dtypes(include=[np.number]).columns.tolist()
    else:
        # Return all columns for classification (can be categorical or numeric)
        return df.columns.tolist()

def prepare_features(df, target_column, columns_to_drop=None):
    """Prepare features and target for ML"""
    if columns_to_drop is None:
        columns_to_drop = []
    
    # Drop specified columns
    df_processed = df.drop(columns=columns_to_drop, errors='ignore')
    
    # Separate features and target
    X = df_processed.drop(columns=[target_column])
    y = df_processed[target_column]
    
    # Handle categorical variables
    categorical_columns = X.select_dtypes(include=['object']).columns
    for col in categorical_columns:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
    
    # Handle categorical target for classification
    if y.dtype == 'object':
        le_target = LabelEncoder()
        y = le_target.fit_transform(y)
    
    return X, y

def train_model(X, y, algorithm, task_type):
    """Train ML model based on selected algorithm"""
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features for algorithms that need it
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Initialize model based on algorithm
    if algorithm == 'linear_regression':
        model = LinearRegression()
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'multiple_regression':
        model = LinearRegression()
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'polynomial_regression':
        poly_features = PolynomialFeatures(degree=2)
        X_train_poly = poly_features.fit_transform(X_train)
        X_test_poly = poly_features.transform(X_test)
        model = LinearRegression()
        X_train_final, X_test_final = X_train_poly, X_test_poly
    elif algorithm == 'lasso_regression':
        model = Lasso(alpha=0.1)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'ridge_regression':
        model = Ridge(alpha=1.0)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'ordinal_ridge':
        model = Ridge(alpha=1.0)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'xgboost_regressor':
        model = xgb.XGBRegressor(random_state=42)
        X_train_final, X_test_final = X_train, X_test
    elif algorithm == 'adaboost_regressor':
        model = AdaBoostRegressor(random_state=42)
        X_train_final, X_test_final = X_train, X_test
    elif algorithm == 'gradient_boost_regressor':
        model = GradientBoostingRegressor(random_state=42)
        X_train_final, X_test_final = X_train, X_test
    elif algorithm == 'knn_regressor':
        model = KNeighborsRegressor(n_neighbors=5)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'logistic_regression':
        model = LogisticRegression(random_state=42)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'multinomial_logistic':
        model = LogisticRegression(multi_class='multinomial', random_state=42)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'lasso_logistic':
        model = LogisticRegression(penalty='l1', solver='liblinear', random_state=42)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'ridge_logistic':
        model = LogisticRegression(penalty='l2', random_state=42)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'xgboost_classifier':
        model = xgb.XGBClassifier(random_state=42)
        X_train_final, X_test_final = X_train, X_test
    elif algorithm == 'adaboost_classifier':
        model = AdaBoostClassifier(random_state=42)
        X_train_final, X_test_final = X_train, X_test
    elif algorithm == 'gradient_boost_classifier':
        model = GradientBoostingClassifier(random_state=42)
        X_train_final, X_test_final = X_train, X_test
    elif algorithm == 'knn_classifier':
        model = KNeighborsClassifier(n_neighbors=5)
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    elif algorithm == 'naive_bayes':
        model = GaussianNB()
        X_train_final, X_test_final = X_train_scaled, X_test_scaled
    
    # Train model
    model.fit(X_train_final, y_train)
    
    # Make predictions
    y_pred = model.predict(X_test_final)
    
    # Calculate metrics
    if task_type == 'regression':
        score = r2_score(y_test, y_pred)
        metrics = {
            'r2_score': score,
            'mse': mean_squared_error(y_test, y_pred),
            'mae': mean_absolute_error(y_test, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred))
        }
    else:
        score = accuracy_score(y_test, y_pred)
        metrics = {
            'accuracy': score,
            'precision': precision_score(y_test, y_pred, average='weighted'),
            'recall': recall_score(y_test, y_pred, average='weighted'),
            'f1_score': f1_score(y_test, y_pred, average='weighted')
        }
    
    return model, score, metrics, y_test, y_pred

def create_visualization(y_test, y_pred, task_type, algorithm):
    """Create visualization for model results"""
    if task_type == 'regression':
        # Scatter plot for regression
        fig = px.scatter(
            x=y_test, y=y_pred,
            labels={'x': 'Actual Values', 'y': 'Predicted Values'},
            title=f'{algorithm} - Actual vs Predicted Values'
        )
        fig.add_shape(
            type="line", line=dict(dash="dash"),
            x0=y_test.min(), y0=y_test.min(),
            x1=y_test.max(), y1=y_test.max()
        )
    else:
        # Confusion matrix for classification
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(y_test, y_pred)
        fig = px.imshow(cm, text_auto=True, aspect="auto",
                       title=f'{algorithm} - Confusion Matrix')
    
    return plot(fig, output_type='div', include_plotlyjs=False)
