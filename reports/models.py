import uuid
from django.db import models

class ReportJob(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pendente'),
        ('PROCESSING', 'Em Processamento'),
        ('COMPLETED', 'Concluído'),
        ('FAILED', 'Falhou'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file_name = models.CharField(max_length=255)
    file = models.FileField(upload_to='reports_uploads/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    progress_percentage = models.IntegerField(default=0)
    total_records = models.IntegerField(default=0)
    processed_records = models.IntegerField(default=0)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"ReportJob {self.id} - {self.file_name} ({self.status})"


class ReportMetric(models.Model):
    job = models.OneToOneField(ReportJob, on_delete=models.CASCADE, related_name='metrics')
    total_volume_brl = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    average_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    max_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    min_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    high_volatility_alerts_count = models.IntegerField(default=0)
    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Metrics for Job {self.job.id}"
