from django.db import models
import uuid

class DataUpload(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.FileField(upload_to='uploads/')
    filename = models.CharField(max_length=255)
    upload_date = models.DateTimeField(auto_now_add=True)
    missing_values = models.IntegerField(default=0)
    duplicate_rows = models.IntegerField(default=0)
    total_rows = models.IntegerField(default=0)
    total_columns = models.IntegerField(default=0)
    is_cleaned = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.filename} - {self.upload_date}"

class MLResult(models.Model):
    TASK_CHOICES = [
        ('regression', 'Regression'),
        ('classification', 'Classification'),
    ]
    
    data_upload = models.ForeignKey(DataUpload, on_delete=models.CASCADE)
    task_type = models.CharField(max_length=20, choices=TASK_CHOICES)
    target_column = models.CharField(max_length=100)
    dropped_columns = models.JSONField(default=list)
    algorithm = models.CharField(max_length=50)
    score = models.FloatField()
    additional_metrics = models.JSONField(default=dict)
    created_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.algorithm} - {self.task_type} - Score: {self.score}"
