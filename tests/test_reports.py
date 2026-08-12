import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from reports.models import ReportJob

@pytest.mark.django_db
def test_report_job_creation_model():
    job = ReportJob.objects.create(
        file_name="bovespa_test.csv",
        status="PENDING"
    )
    assert job.status == "PENDING"
    assert job.progress_percentage == 0
    assert str(job.file_name) == "bovespa_test.csv"
