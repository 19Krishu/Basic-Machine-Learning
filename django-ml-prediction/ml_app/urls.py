from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('data-quality/', views.data_quality, name='data_quality'),
    path('data-preview/', views.data_preview, name='data_preview'),
    path('task-selection/', views.task_selection, name='task_selection'),
    path('column-selection/', views.column_selection, name='column_selection'),
    path('algorithm-selection/', views.algorithm_selection, name='algorithm_selection'),
    path('model-training/', views.model_training, name='model_training'),
    path('new-prediction/', views.new_prediction, name='new_prediction'),
    path('results-history/', views.results_history, name='results_history'),
]
