from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/reports/(?P<job_id>[0-9a-f-]+)/$', consumers.ReportProgressConsumer.as_asgi()),
]
