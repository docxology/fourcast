"""Compare three responses to an unconfirmed Cut in six isolated rehearsals.

Run PYTHONPATH=src:. python -B -m scripts.probe_recovery from the repository root.
Each trial talks only to its own temporary loopback server and in-memory show.
"""

import json
from unittest.mock import patch

from fourcast.console import Console
from scripts.probe_protocol import CountedShow, post, read_state, serving


FAULTS = {"dispatch_failure": "dispatch", "refresh_failure": "state"}
POLICIES = ("replay", "fresh", "conditional")


def cut(state):
    return dict(action="take", style="cut", guard=state["guard"], ticket=state["ticket"])


def recovery_command(policy, original, observed, target):
    """Choose at most one further request, keeping the original destination fixed."""
    if policy == "replay":
        return original
    if policy == "fresh":
        return cut(observed)
    if policy == "conditional":
        if observed["program"] != target and observed["preview"] == target:
            return cut(observed)
        return None
    raise ValueError(f"Unknown recovery policy: {policy}")


def trial(case, policy):
    show = CountedShow()
    desk = Console(show, mode="rehearsal")
    with serving(desk) as server:
        initial = read_state(server)
        if (initial["program"], initial["preview"]) != ("Opening", "Holding"):
            raise RuntimeError("The sample show's initial scenes have changed.")
        target = initial["preview"]
        original = cut(initial)
        # Limit the fault to the first action. The subsequent reads must succeed.
        with patch.object(desk, FAULTS[case], side_effect=RuntimeError("injected fault")) as fault:
            statuses = [post(server, "/action", original)[0]]
            fault.assert_called_once()
        if statuses != [503]:
            raise RuntimeError(f"Expected an unconfirmed Cut, got {statuses}.")

        observed = read_state(server)
        command = recovery_command(policy, original, observed, target)
        reply_program = None
        if command is not None:
            status, response = post(server, "/action", command)
            statuses.append(status)
            if status == 200:
                reply_program = response["program"]
        final = read_state(server)
        return dict(
            case=case,
            policy=policy,
            http=statuses,
            observed_program=observed["program"],
            observed_preview=observed["preview"],
            retry_reply_program=reply_program,
            triggers=show.triggers,
            program=final["program"],
            preview=final["preview"],
        )


def experiment():
    return [trial(case, policy) for case in FAULTS for policy in POLICIES]


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
