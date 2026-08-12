from rest_framework import serializers
from .models import ReportJob, ReportMetric

class ReportMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportMetric
        fields = [
            'total_volume_brl',
            'average_price',
            'max_price',
            'min_price',
            'high_volatility_alerts_count',
            'generated_at'
        ]

class ReportJobSerializer(serializers.ModelSerializer):
    metrics = ReportMetricSerializer(read_only=True)

    class Meta:
        model = ReportJob
        fields = [
            'id',
            'file_name',
            'status',
            'progress_percentage',
            'total_records',
            'processed_records',
            'error_message',
            'created_at',
            'updated_at',
            'metrics'
        ]

class ReportFileUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
