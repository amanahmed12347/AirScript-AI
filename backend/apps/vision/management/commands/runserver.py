from daphne.management.commands.runserver import Command as DaphneCommand
from daphne.server import Server

from apps.vision.transport import VisionInbox


class LocalServer(Server):
    def create_application(self, protocol, scope):
        queue = super().create_application(protocol, scope)
        if (
            queue is not None
            and scope["type"] == "websocket"
            and scope["path"] == "/ws/vision/frames/"
        ):
            return VisionInbox(queue, protocol)
        return queue


class Command(DaphneCommand):
    server_cls = LocalServer
