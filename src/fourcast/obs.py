"""Inspect an authenticated OBS WebSocket server on the local machine."""
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time
from uuid import uuid4

from simple_websocket import Client, ConnectionClosed

METER_EVENTS = 1 << 16


def default_config():
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    elif sys.platform == "win32":
        base = Path(os.environ["APPDATA"])
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "obs-studio" / "plugin_config" / "obs-websocket" / "config.json"


def validate_config(config: object) -> tuple[int, str]:
    """Validate local settings without opening a socket or echoing credentials."""
    if not isinstance(config, dict):
        raise ValueError("OBS WebSocket config must be a JSON object")
    port = config.get("server_port", 4455)
    password = config.get("server_password")
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("OBS WebSocket server_port must be an integer from 1 to 65535")
    if not isinstance(password, str) or not password:
        raise ValueError("Set a nonempty OBS WebSocket server_password before connecting")
    return port, password


def load_config(config_path: Path | None = None) -> tuple[int, str]:
    """Read the selected local configuration; validation does not contact OBS."""
    path = config_path or default_config()
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid OBS WebSocket JSON in {path} at line {exc.lineno}, column {exc.colno}"
        ) from None
    except UnicodeError:
        raise ValueError(f"OBS WebSocket config {path} must contain UTF-8 JSON") from None
    try:
        return validate_config(config)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from None


def encoded_hash(value):
    return base64.b64encode(hashlib.sha256(value.encode()).digest()).decode()


class OBS:
    def __init__(self, config_path=None):
        port, password = load_config(config_path)
        self.client = Client.connect(
            f"ws://127.0.0.1:{port}/",
            subprotocols=["obswebsocket.json"],
            max_message_size=16 * 1024 * 1024,
        )
        try:
            hello = self.receive(8)
            challenge = hello["d"].get("authentication") if hello and hello["op"] == 0 else None
            if not isinstance(challenge, dict) or any(
                not isinstance(challenge.get(key), str) or not challenge[key]
                for key in ("salt", "challenge")
            ):
                raise RuntimeError("Expected an authenticated OBS WebSocket greeting")
            secret = encoded_hash(password + challenge["salt"])
            self.send(1, {
                "rpcVersion": 1,
                "eventSubscriptions": 0,
                "authentication": encoded_hash(secret + challenge["challenge"]),
            })
            reply = self.receive(8)
            if not reply or reply["op"] != 2:
                raise RuntimeError("OBS WebSocket authentication failed")
        except BaseException:
            self.close()
            raise

    def send(self, opcode, data):
        self.client.send(json.dumps({"op": opcode, "d": data}))

    def receive(self, timeout):
        message = self.client.receive(timeout=timeout)
        if message is None:
            return None
        try:
            packet = json.loads(message)
        except (TypeError, ValueError, RecursionError):
            raise RuntimeError("Malformed OBS WebSocket message") from None
        if (not isinstance(packet, dict) or type(packet.get("op")) is not int
                or not isinstance(packet.get("d"), dict)):
            raise RuntimeError("Malformed OBS WebSocket envelope")
        return packet

    def call(self, request, **data):
        request_id = uuid4().hex
        self.send(6, {"requestType": request, "requestId": request_id, "requestData": data})
        deadline = time.monotonic() + 8
        while (remaining := deadline - time.monotonic()) > 0:
            message = self.receive(remaining)
            if message is None:
                break
            response = message["d"]
            if message["op"] != 7 or response.get("requestId") != request_id:
                continue
            status = response.get("requestStatus")
            if (not isinstance(status, dict) or type(status.get("result")) is not bool
                    or type(status.get("code")) is not int
                    or not isinstance(response.get("responseData", {}), dict)):
                raise RuntimeError("Malformed OBS WebSocket response")
            if not status["result"]:
                # Server comments may include source URLs or other operator settings.
                raise RuntimeError(f"{request} failed (OBS code {status['code']})")
            return response.get("responseData", {})
        raise RuntimeError(f"{request} timed out")

    def close(self):
        try:
            self.client.close()
        except (ConnectionClosed, OSError):
            pass

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.close()


def dbfs(amplitude):
    return round(20 * math.log10(amplitude), 2) if amplitude > 0 else None
