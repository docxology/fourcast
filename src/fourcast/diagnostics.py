"""One-shot OBS checks. Keep names, UUIDs, images and credentials local."""
from .console import Console, Refused
from .obs import OBS


class Reader:
    """A short-lived socket without a background meter subscription."""
    epoch = "preflight"

    def __init__(self, client):
        self.client = client
        self.output_list_reads = 0

    def call(self, request, **params):
        if not request.startswith("Get"):
            raise Refused("Diagnostics only support observations.")
        result = self.client.call(request, **params)
        if request == "GetOutputList":
            self.output_list_reads += 1
        return result


def inspect_obs(client, binding=None):
    probe = Reader(client)
    desk = Console(probe, mode="test", binding=binding)
    before, _ = desk.context()
    after, _ = desk.context()
    if before["guard"] != after["guard"]:
        raise Refused("OBS changed during the check.")
    states = {k: after[k] for k in ("stream", "record", "camera", "replay", "reconnecting")}
    result = "locked" if after["lock"] else "observed"
    if not after["studio"] and result == "observed":
        result = "studio_off"
    return dict(status=result, studio=after["studio"], sceneCount=len(after["scenes"]),
                previewMatchesProgram=after["preview"] == after["program"] if after["studio"] else None,
                outputs=states, bindingChecked=binding is not None, reason=after["lock"] or None,
                outputListChecked=probe.output_list_reads == 2)


def doctor(config=None, binding=None):
    try:
        with OBS(config) as client:
            return inspect_obs(client, binding)
    except Refused:
        return {"status": "unstable", "reason": "Check Program, Preview and output status in OBS."}
    except Exception:
        # All details remain on the host, even when a configuration path is sensitive.
        return {"status": "unavailable", "reason": "Check local OBS, authentication and WebSocket configuration."}
