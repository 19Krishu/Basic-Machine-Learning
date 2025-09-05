from django.contrib import admin
from .models import DataUpload, MLResult

@admin.register(DataUpload)
class DataUploadAdmin(admin.ModelAdmin):
    list_display = ['filename', 'upload_date', 'total_rows', 'total_columns', 'missing_values', 'duplicate_rows', 'is_cleaned']
    list_filter = ['upload_date', 'is_cleaned']
    search_fields = ['filename']

@admin.register(MLResult)
class MLResultAdmin(admin.ModelAdmin):
    list_display = ['data_upload', 'task_type', 'algorithm', 'target_column', 'score', 'created_date']
    list_filter = ['task_type', 'algorithm', 'created_date']
    search_fields = ['target_column', 'algorithm']
