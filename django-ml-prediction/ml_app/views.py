from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.conf import settings
import os
import pandas as pd
from .forms import *
from .models import DataUpload, MLResult
from .utils import *

def home(request):
    """Home page with file upload"""
    if request.method == 'POST':
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            
            # Save file
            data_upload = DataUpload(
                file=file,
                filename=file.name
            )
            data_upload.save()
            
            # Analyze data quality
            file_path = data_upload.file.path
            try:
                df = load_data(file_path)
                quality_info = analyze_data_quality(df)
                
                # Update model with quality info
                data_upload.missing_values = quality_info['missing_values']
                data_upload.duplicate_rows = quality_info['duplicate_rows']
                data_upload.total_rows = quality_info['total_rows']
                data_upload.total_columns = quality_info['total_columns']
                data_upload.save()
                
                # Store data upload ID in session
                request.session['data_upload_id'] = str(data_upload.id)
                
                # Check if cleaning is needed
                if quality_info['missing_values'] > 0 or quality_info['duplicate_rows'] > 0:
                    return redirect('data_quality')
                else:
                    return redirect('data_preview')
                    
            except Exception as e:
                messages.error(request, f'Error processing file: {str(e)}')
                data_upload.delete()
    else:
        form = FileUploadForm()
    
    return render(request, 'ml_app/home.html', {'form': form})

def data_quality(request):
    """Show data quality issues and cleaning options"""
    data_upload_id = request.session.get('data_upload_id')
    if not data_upload_id:
        return redirect('home')
    
    try:
        data_upload = DataUpload.objects.get(id=data_upload_id)
    except DataUpload.DoesNotExist:
        return redirect('home')
    
    if request.method == 'POST':
        form = DataCleaningForm(request.POST)
        if form.is_valid():
            # Load and clean data
            df = load_data(data_upload.file.path)
            df_cleaned = clean_data(
                df,
                missing_strategy=form.cleaned_data['missing_value_strategy'],
                drop_duplicates=form.cleaned_data['drop_duplicates']
            )
            
            # Save cleaned data
            cleaned_file_path = data_upload.file.path.replace('.csv', '_cleaned.csv').replace('.xlsx', '_cleaned.csv')
            df_cleaned.to_csv(cleaned_file_path, index=False)
            
            # Update model
            data_upload.is_cleaned = True
            data_upload.save()
            
            # Store cleaned file path in session
            request.session['cleaned_file_path'] = cleaned_file_path
            
            return redirect('data_preview')
    else:
        form = DataCleaningForm()
    
    context = {
        'form': form,
        'data_upload': data_upload,
    }
    return render(request, 'ml_app/data_quality.html', context)

def data_preview(request):
    """Show data preview and description"""
    data_upload_id = request.session.get('data_upload_id')
    if not data_upload_id:
        return redirect('home')
    
    try:
        data_upload = DataUpload.objects.get(id=data_upload_id)
    except DataUpload.DoesNotExist:
        return redirect('home')
    
    # Load data (cleaned if available)
    file_path = request.session.get('cleaned_file_path', data_upload.file.path)
    df = load_data(file_path)
    
    # Get first 20 rows and description
    preview_data = df.head(20)
    description = df.describe()
    
    context = {
        'data_upload': data_upload,
        'preview_data': preview_data.to_html(classes='table table-striped'),
        'description': description.to_html(classes='table table-striped'),
        'columns': df.columns.tolist(),
        'shape': df.shape,
    }
    return render(request, 'ml_app/data_preview.html', context)

def task_selection(request):
    """Select regression or classification task"""
    data_upload_id = request.session.get('data_upload_id')
    if not data_upload_id:
        return redirect('home')
    
    if request.method == 'POST':
        form = TaskSelectionForm(request.POST)
        if form.is_valid():
            task_type = form.cleaned_data['task_type']
            request.session['task_type'] = task_type
            return redirect('column_selection')
    else:
        form = TaskSelectionForm()
    
    return render(request, 'ml_app/task_selection.html', {'form': form})

def column_selection(request):
    """Select target column and columns to drop"""
    data_upload_id = request.session.get('data_upload_id')
    task_type = request.session.get('task_type')
    
    if not data_upload_id or not task_type:
        return redirect('home')
    
    try:
        data_upload = DataUpload.objects.get(id=data_upload_id)
    except DataUpload.DoesNotExist:
        return redirect('home')
    
    # Load data
    file_path = request.session.get('cleaned_file_path', data_upload.file.path)
    df = load_data(file_path)
    
    # Get suitable columns
    suitable_columns = get_suitable_columns(df, task_type)
    
    if request.method == 'POST':
        form = ColumnSelectionForm(suitable_columns, task_type, request.POST)
        if form.is_valid():
            target_column = form.cleaned_data['target_column']
            columns_to_drop = form.cleaned_data['columns_to_drop']
            
            request.session['target_column'] = target_column
            request.session['columns_to_drop'] = columns_to_drop
            
            return redirect('algorithm_selection')
    else:
        form = ColumnSelectionForm(suitable_columns, task_type)
    
    context = {
        'form': form,
        'task_type': task_type,
        'suitable_columns': suitable_columns,
    }
    return render(request, 'ml_app/column_selection.html', context)

def algorithm_selection(request):
    """Select ML algorithm"""
    task_type = request.session.get('task_type')
    if not task_type:
        return redirect('home')
    
    if request.method == 'POST':
        form = AlgorithmSelectionForm(task_type, request.POST)
        if form.is_valid():
            algorithm = form.cleaned_data['algorithm']
            request.session['algorithm'] = algorithm
            return redirect('model_training')
    else:
        form = AlgorithmSelectionForm(task_type)
    
    return render(request, 'ml_app/algorithm_selection.html', {'form': form, 'task_type': task_type})

def model_training(request):
    """Train model and show results"""
    # Get all session data
    data_upload_id = request.session.get('data_upload_id')
    task_type = request.session.get('task_type')
    target_column = request.session.get('target_column')
    columns_to_drop = request.session.get('columns_to_drop', [])
    algorithm = request.session.get('algorithm')
    
    if not all([data_upload_id, task_type, target_column, algorithm]):
        return redirect('home')
    
    try:
        data_upload = DataUpload.objects.get(id=data_upload_id)
    except DataUpload.DoesNotExist:
        return redirect('home')
    
    # Load data and prepare features
    file_path = request.session.get('cleaned_file_path', data_upload.file.path)
    df = load_data(file_path)
    
    try:
        X, y = prepare_features(df, target_column, columns_to_drop)
        
        # Train model
        model, score, metrics, y_test, y_pred = train_model(X, y, algorithm, task_type)
        
        # Create visualization
        visualization = create_visualization(y_test, y_pred, task_type, algorithm)
        
        # Save results
        ml_result = MLResult.objects.create(
            data_upload=data_upload,
            task_type=task_type,
            target_column=target_column,
            dropped_columns=columns_to_drop,
            algorithm=algorithm,
            score=score,
            additional_metrics=metrics
        )
        
        context = {
            'data_upload': data_upload,
            'task_type': task_type,
            'target_column': target_column,
            'algorithm': algorithm,
            'score': score,
            'metrics': metrics,
            'visualization': visualization,
            'ml_result': ml_result,
        }
        
        return render(request, 'ml_app/results.html', context)
        
    except Exception as e:
        messages.error(request, f'Error training model: {str(e)}')
        return redirect('algorithm_selection')

def new_prediction(request):
    """Start new prediction with same data"""
    # Keep data_upload_id but clear other session data
    keys_to_clear = ['task_type', 'target_column', 'columns_to_drop', 'algorithm']
    for key in keys_to_clear:
        request.session.pop(key, None)
    
    return redirect('task_selection')

def results_history(request):
    """Show all previous results"""
    results = MLResult.objects.all().order_by('-created_date')
    return render(request, 'ml_app/results_history.html', {'results': results})
