from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from drf_spectacular.utils import extend_schema
from .models import ReportJob
from .serializers import ReportJobSerializer, ReportFileUploadSerializer
from .tasks import process_report_file_task

class ReportFileUploadView(generics.CreateAPIView):
    serializer_class = ReportFileUploadSerializer
    parser_classes = (MultiPartParser, FormParser)

    @extend_schema(
        summary="Upload de arquivo financeiro para processamento assíncrono",
        description="Recebe o arquivo em lote CSV/TXT, registra o job e retorna HTTP 202 Accepted imediatamente com o ID da tarefa.",
        responses={202: ReportJobSerializer}
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_file = serializer.validated_data['file']
        
        job = ReportJob.objects.create(
            file_name=uploaded_file.name,
            file=uploaded_file,
            status='PENDING'
        )

        # Despachar task do Celery em segundo plano
        process_report_file_task.delay(str(job.id))

        response_serializer = ReportJobSerializer(job)
        return Response(response_serializer.data, status=status.HTTP_202_ACCEPTED)


class ReportJobDetailView(generics.RetrieveAPIView):
    queryset = ReportJob.objects.all()
    serializer_class = ReportJobSerializer
    lookup_field = 'id'

    @extend_schema(
        summary="Consultar status e estatísticas do relatório",
        description="Retorna o progresso atual do processamento ou as métricas consolidadas se concluído."
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
