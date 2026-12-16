"""Project one in-process SynthOBS observation onto the operator desk."""
from datetime import datetime, timezone
import math
import time


def wind_status(reader):
    """A weather failure must neither block OBS commands nor retain a speed."""
    try:
        now = datetime.now(timezone.utc)
        state, health = reader.sample.snapshot(now, time.monotonic())
        if state["status"] == health["status"] == "waiting":
            return {"status": "waiting"}
        if (state["status"] == health["status"] == "current" and health["reason"] == "fresh"
                and state["observed"] == health["observed"]):
            stamp = datetime.fromisoformat(state["observed"])
            if stamp.tzinfo is None:
                return {"status": "hold"}
            observed = stamp.astimezone(timezone.utc)
            speed = state["speed"]
            ttl = state["expiresIn"]
            if (type(speed) in (int, float) and math.isfinite(speed) and speed > 0 and
                    type(ttl) in (int, float) and ttl == health["expiresIn"] and 0 < ttl <= 90):
                age = (now - observed).total_seconds()
                if 0 <= age < 600:
                    return dict(status="current", observed=observed.isoformat(), speed=speed,
                                expiresIn=min(ttl, 600 - age))
    except Exception:
        # The optional reader may have an incompatible sample schema.
        pass
    return {"status": "hold"}
