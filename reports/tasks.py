import os
import pandas as pd
from celery import shared_task
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import ReportJob, ReportMetric

@shared_task(bind=True)
def process_report_file_task(self, job_id: str):
    """
    Task do Celery que executa o processamento em lote via Streaming (Chunks de 10.000 linhas)
    sem estourar a memória RAM e enviando atualizações em tempo real via WebSockets.
    """
    try:
        job = ReportJob.objects.get(id=job_id)
        job.status = 'PROCESSING'
        job.save()

        channel_layer = get_channel_layer()
        group_name = f"report_{job_id}"

        file_path = job.file.path

        # 1. Contagem rápida de linhas para cálculo do progresso
        total_rows = 0
        with open(file_path, 'r', encoding='utf-8') as f:
            total_rows = sum(1 for line in f) - 1  # descontando cabeçalho

        if total_rows <= 0:
            total_rows = 1

        job.total_records = total_rows
        job.save()

        # Acumuladores globais em memória baixa
        total_volume = 0.0
        sum_prices = 0.0
        max_price = float('-inf')
        min_price = float('inf')
        alerts_count = 0
        processed_count = 0

        chunk_size = 10_000

        # 2. Leitura em Chunks com Pandas (Memory-Friendly)
        for chunk in pd.read_csv(file_path, chunksize=chunk_size):
            # Validação e Limpeza
            chunk['price'] = pd.to_numeric(chunk['price'], errors='coerce').fillna(0.0)
            chunk['quantity'] = pd.to_numeric(chunk['quantity'], errors='coerce').fillna(0)

            chunk['volume'] = chunk['price'] * chunk['quantity']

            # Acumulação dos dados
            chunk_volume = chunk['volume'].sum()
            chunk_max = chunk['price'].max()
            chunk_min = chunk['price'].min()
            chunk_alerts = (chunk['price'] > 500.0).sum()  # Exemplo de Alerta de Volatilidade

            total_volume += float(chunk_volume)
            sum_prices += float(chunk['price'].sum())
            if chunk_max > max_price:
                max_price = float(chunk_max)
            if chunk_min < min_price:
                min_price = float(chunk_min)
            alerts_count += int(chunk_alerts)

            processed_count += len(chunk)
            progress = int((processed_count / total_rows) * 100)
            progress = min(progress, 100)

            # Atualizar status no banco
            job.processed_records = processed_count
            job.progress_percentage = progress
            job.save(update_fields=['processed_records', 'progress_percentage'])

            # 3. Notificar o Frontend em Tempo Real via WebSocket
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    group_name,
                    {
                        "type": "report_progress",
                        "progress": progress,
                        "processed_records": processed_count,
                        "total_records": total_rows,
                        "status": "PROCESSING"
                    }
                )

        # 4. Finalização & Gravação das Métricas Calculadas
        avg_price = sum_prices / processed_count if processed_count > 0 else 0.0

        ReportMetric.objects.create(
            job=job,
            total_volume_brl=round(total_volume, 2),
            average_price=round(avg_price, 2),
            max_price=round(max_price if max_price != float('-inf') else 0.0, 2),
            min_price=round(min_price if min_price != float('inf') else 0.0, 2),
            high_volatility_alerts_count=alerts_count
        )

        job.status = 'COMPLETED'
        job.progress_percentage = 100
        job.save()

        # Notificar Conclusão no WebSocket
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                group_name,
                {
                    "type": "report_progress",
                    "progress": 100,
                    "processed_records": processed_count,
                    "total_records": total_rows,
                    "status": "COMPLETED"
                }
            )

    except Exception as ex:
        if 'job' in locals():
            job.status = 'FAILED'
            job.error_message = str(ex)
            job.save()
            
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    group_name,
                    {
                        "type": "report_progress",
                        "progress": job.progress_percentage,
                        "status": "FAILED",
                        "error": str(ex)
                    }
                )
        raise ex
