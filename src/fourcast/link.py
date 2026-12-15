"""OBS connections. One serialized command channel and an independent meter feed."""
import threading
import time
import uuid

from simple_websocket import ConnectionClosed

from .obs import METER_EVENTS, OBS, dbfs


def channel_peaks(event):
    result = {}
    for entry in event.get("inputs", []):
        channels = entry.get("inputLevelsMul", [])
        if channels:
            result[entry["inputName"]] = {
                "levels": [dbfs(channel[1]) for channel in channels[:2]],
                "input": dbfs(max(channel[2] for channel in channels)),
            }
    return result


class Link:
    def __init__(self, config=None):
        self.config = config
        self.connection = None
        self.epoch = None
        self.latest = (0, {})
        self.stop = threading.Event()
        self.worker = threading.Thread(target=self._listen, daemon=True)
        self.worker.start()

    def call(self, request, **data):
        if self.connection is None:
            self.connection = OBS(self.config)
            self.epoch = uuid.uuid4().hex
        return self.connection.call(request, **data)

    def reset(self):
        if self.connection:
            self.connection.close()
            self.connection = None
        self.latest = (0, {})

    def meters(self):
        at, signals = self.latest
        return signals if time.monotonic() - at < 1.5 else {}

    def _listen(self):
        while not self.stop.is_set():
            try:
                with OBS(self.config) as client:
                    client.send(3, {"eventSubscriptions": METER_EVENTS})
                    last_event = time.monotonic()
                    while not self.stop.is_set():
                        message = client.receive(0.4)
                        if time.monotonic() - last_event > 4:
                            # Recover a stalled subscription without resetting commands.
                            raise RuntimeError("Meter feed expired")
                        if message and message.get("op") == 5:
                            data = message["d"]
                            if data["eventType"] == "InputVolumeMeters":
                                last_event = time.monotonic()
                                self.latest = (last_event, channel_peaks(data["eventData"]))
            except (OSError, RuntimeError, ValueError, ConnectionClosed, KeyError):
                self.latest = (0, {})
                self.stop.wait(3)

    def close(self):
        self.stop.set()
        self.reset()
        self.worker.join(timeout=1)
