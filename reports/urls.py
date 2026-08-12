from django.urls import path
from .views import ReportFileUploadView, ReportJobDetailView

urlpatterns = [
    path('upload/', ReportFileUploadView.as_view(), name='report-upload'),
    path('<uuid:id>/', ReportJobDetailView.as_view(), name='report-detail'),
]
