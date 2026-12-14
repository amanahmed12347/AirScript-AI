class VisionInbox:
    """Cap Daphne's per-connection ASGI input before it buffers a vision burst."""

    def __init__(self, queue, protocol):
        self.queue = queue
        self.protocol = protocol
        self.overflowed = False

    def put_nowait(self, event):
        if event["type"] == "websocket.receive":
            if self.overflowed:
                return
            if self.queue.qsize() >= 3:
                self.overflowed = True
                self.protocol.serverClose(code=1008)
                return
        self.queue.put_nowait(event)
