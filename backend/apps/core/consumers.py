from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.conf import settings


class SystemStatusConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.accept()
        await self.send_json({"type": "system.status", "backend": "available",
                              "version": settings.VERSION})
        await self.close(code=1000)
