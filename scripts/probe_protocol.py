"""Reproduce the manuscript's Take experiment with the in-memory show only.

From the repository root run PYTHONPATH=src python -B scripts/probe_protocol.py.
The only listener is a temporary loopback port. No OBS configuration is read.
"""

from contextlib import closing, contextmanager
from http.client import HTTPConnection
import json
from threading import Thread
import time
from unittest.mock import patch

from fourcast.console import Console
from fourcast.rehearsal import Rehearsal
from fourcast.server import Server


CASES = (
    "baseline",
    "changed_preview",
    "replayed_ticket",
    "expired_ticket",
    "busy",
    "active_recording",
    "dispatch_failure",
    "refresh_failure",
)


class CountedShow(Rehearsal):
    """Count completed simulated transitions independently of the HTTP replies."""

    def __init__(self):
        super().__init__()
        self.triggers = 0

    def call(self, request, **params):
        result = super().call(request, **params)
        if request == "TriggerStudioModeTransition":
            self.triggers += 1
        return result


@contextmanager
def serving(desk):
    with Server(desk) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


def post(server, path, payload):
    headers = {
        "Content-Type": "application/json",
        "Origin": server.origin,
        "X-Desk-Key": server.token,
    }
    with closing(HTTPConnection(*server.server_address, timeout=4)) as client:
        client.request("POST", path, json.dumps(payload), headers)
        response = client.getresponse()
        return response.status, json.loads(response.read())


def read_state(server):
    status, state = post(server, "/state", {})
    if status != 200:
        raise RuntimeError(f"State read failed with HTTP {status}")
    return state


def episode(case):
    show = CountedShow()
    if case == "active_recording":
        show.starts["record"] = time.monotonic()
    desk = Console(show, mode="test" if case == "active_recording" else "rehearsal")
    with serving(desk) as server:
        initial = read_state(server)
        if (initial["program"], initial["preview"]) != ("Opening", "Holding"):
            raise RuntimeError("The sample show's initial scenes have changed.")
        if case == "active_recording" and not (initial["record"] and initial["lock"]):
            raise RuntimeError("Expected Test mode to lock on simulated recording.")
        ticket = initial["ticket"]
        command = dict(
            action="take", style="cut", guard=initial["guard"], ticket=ticket
        )

        def take():
            return post(server, "/action", command)[0]

        if case == "changed_preview":
            show.preview = "Slides"
        elif case == "expired_ticket":
            guard, issued = server.tickets[ticket]
            server.tickets[ticket] = (guard, issued - 6)

        if case == "busy":
            with server.lock:
                statuses = [take()]
        elif case == "replayed_ticket":
            statuses = [take(), take()]
        elif case in ("dispatch_failure", "refresh_failure"):
            # The HTTP handler calls dispatch before the cut and state after it.
            method = "dispatch" if case == "dispatch_failure" else "state"
            with patch.object(desk, method, side_effect=RuntimeError("injected fault")):
                statuses = [take()]
        else:
            statuses = [take()]

        final = read_state(server)
        return dict(
            case=case,
            http=statuses,
            triggers=show.triggers,
            program=final["program"],
            preview=final["preview"],
        )


def experiment():
    return [episode(case) for case in CASES]


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
