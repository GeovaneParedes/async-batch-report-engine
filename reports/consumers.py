import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ReportProgressConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.job_id = self.scope['url_route']['kwargs']['job_id']
        self.group_name = f"report_{self.job_id}"

        # Entrar no grupo do Redis Channel Layer
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

        await self.send(text_data=json.dumps({
            "message": f"Conectado ao canal do relatório {self.job_id}",
            "status": "CONNECTED"
        }))

    async def disconnect(self, close_code):
        # Sair do grupo do Redis
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def report_progress(self, event):
        # Enviar atualização para o WebSocket do Cliente
        await self.send(text_data=json.dumps(event))
