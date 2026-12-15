"""OBS connections. One serialized command channel and an independent meter feed."""
import math
import threading
import time
import uuid

from simple_websocket import ConnectionClosed

from .obs import METER_EVENTS, OBS, dbfs


def _meter_channel(channel):
    if not isinstance(channel, list) or len(channel) < 3:
        return False
    for value in channel[1:3]:
        if type(value) not in (float, int) or value < 0:
            return False
        if type(value) is float and not math.isfinite(value):
            return False
    return True


def channel_peaks(event):
    """Skip malformed inputs without losing other channels or the subscription."""
    inputs = event.get("inputs") if isinstance(event, dict) else None
    if not isinstance(inputs, list):
        return {}
    result = {}
    for entry in inputs:
        if not isinstance(entry, dict) or not isinstance(entry.get("inputName"), str):
            continue
        channels = entry.get("inputLevelsMul", [])
        if not isinstance(channels, list) or not channels:
            continue
        if not all(_meter_channel(channel) for channel in channels):
            continue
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
                        if isinstance(message, dict) and message.get("op") == 5:
                            data = message.get("d")
                            if isinstance(data, dict) and data.get("eventType") == "InputVolumeMeters":
                                last_event = time.monotonic()
                                self.latest = (last_event, channel_peaks(data.get("eventData")))
            except (OSError, RuntimeError, ValueError, ConnectionClosed, KeyError):
                self.latest = (0, {})
                self.stop.wait(3)

    def close(self):
        self.stop.set()
        self.reset()
        self.worker.join(timeout=1)
