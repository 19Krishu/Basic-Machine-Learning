from django import forms

class FileUploadForm(forms.Form):
    file = forms.FileField(
        label='Upload CSV or XLSX file',
        widget=forms.FileInput(attrs={'accept': '.csv,.xlsx,.xls', 'class': 'form-control'})
    )

class DataCleaningForm(forms.Form):
    MISSING_VALUE_CHOICES = [
        ('drop', 'Drop rows with missing values'),
        ('mean', 'Fill with mean (numeric columns)'),
        ('median', 'Fill with median (numeric columns)'),
        ('mode', 'Fill with mode (categorical columns)'),
    ]
    
    missing_value_strategy = forms.ChoiceField(
        choices=MISSING_VALUE_CHOICES,
        widget=forms.RadioSelect,
        required=True
    )
    
    drop_duplicates = forms.BooleanField(
        label='Drop duplicate rows',
        required=False,
        initial=True
    )

class TaskSelectionForm(forms.Form):
    TASK_CHOICES = [
        ('regression', 'Regression'),
        ('classification', 'Classification'),
    ]
    
    task_type = forms.ChoiceField(
        choices=TASK_CHOICES,
        widget=forms.RadioSelect,
        required=True
    )

class ColumnSelectionForm(forms.Form):
    def __init__(self, columns, task_type, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Target column selection
        self.fields['target_column'] = forms.ChoiceField(
            choices=[(col, col) for col in columns],
            required=True,
            label='Select Target Column'
        )
        
        # Columns to drop
        self.fields['columns_to_drop'] = forms.MultipleChoiceField(
            choices=[(col, col) for col in columns],
            required=False,
            widget=forms.CheckboxSelectMultiple,
            label='Select Columns to Drop (optional)'
        )

class AlgorithmSelectionForm(forms.Form):
    REGRESSION_ALGORITHMS = [
        ('linear_regression', 'Linear Regression'),
        ('multiple_regression', 'Multiple Linear Regression'),
        ('polynomial_regression', 'Polynomial Regression'),
        ('lasso_regression', 'Lasso Regression'),
        ('ridge_regression', 'Ridge Regression'),
        ('ordinal_ridge', 'Ordinal Ridge'),
        ('xgboost_regressor', 'XGBoost Regressor'),
        ('adaboost_regressor', 'AdaBoost Regressor'),
        ('gradient_boost_regressor', 'Gradient Boost Regressor'),
        ('knn_regressor', 'KNN Regressor'),
    ]
    
    CLASSIFICATION_ALGORITHMS = [
        ('logistic_regression', 'Logistic Regression'),
        ('multinomial_logistic', 'Multinomial Logistic Regression'),
        ('lasso_logistic', 'Lasso Logistic Regression'),
        ('ridge_logistic', 'Ridge Logistic Regression'),
        ('xgboost_classifier', 'XGBoost Classifier'),
        ('adaboost_classifier', 'AdaBoost Classifier'),
        ('gradient_boost_classifier', 'Gradient Boost Classifier'),
        ('knn_classifier', 'KNN Classifier'),
        ('naive_bayes', 'Naive Bayes'),
    ]
    
    def __init__(self, task_type, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        if task_type == 'regression':
            choices = self.REGRESSION_ALGORITHMS
        else:
            choices = self.CLASSIFICATION_ALGORITHMS
            
        self.fields['algorithm'] = forms.ChoiceField(
            choices=choices,
            widget=forms.RadioSelect,
            required=True,
            label='Select Algorithm'
        )
