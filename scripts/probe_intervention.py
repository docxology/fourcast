"""Compare two Cut decisions when a second operator changes Preview.

Run PYTHONPATH=src:. python -B -m scripts.probe_intervention at the project root.
Every trial starts a fresh rehearsal server. A single direct adapter call models
a second operator acting outside this bridge, before or after its recovery read.
"""

import json
from unittest.mock import patch

from fourcast.console import Console
from scripts.probe_protocol import CountedShow, post, read_state, serving
from scripts.probe_recovery import FAULTS, cut, recovery_command


TIMINGS = ("before_read", "after_read")
POLICIES = ("program_only", "both")
OUTCOMES = {"Holding": "reached", "Opening": "unresolved", "Slides": "wrong_scene"}


def decide(policy, original, observed, target):
    """Use the last observation and its credentials, without polling again."""
    if policy == "program_only":
        return cut(observed) if observed["program"] != target else None
    if policy == "both":
        return recovery_command("conditional", original, observed, target)
    raise ValueError(f"Unknown policy: {policy}")


def trial(case, timing, policy):
    if timing not in TIMINGS:
        raise ValueError(f"Unknown intervention timing: {timing}")
    show = CountedShow()
    desk = Console(show, mode="rehearsal")
    with serving(desk) as server:
        initial = read_state(server)
        if (initial["program"], initial["preview"]) != ("Opening", "Holding"):
            raise RuntimeError("The sample show's initial scenes have changed.")
        target = initial["preview"]
        original = cut(initial)
        with patch.object(desk, FAULTS[case], side_effect=RuntimeError("injected fault")) as fault:
            statuses = [post(server, "/action", original)[0]]
            fault.assert_called_once()
        if statuses != [503]:
            raise RuntimeError(f"Expected an unconfirmed Cut, got {statuses}.")

        # The outside cue must not consume a ticket or invoke our HTTP handler.
        if timing == "before_read":
            show.call("SetCurrentPreviewScene", sceneUuid="Slides")
        observed = read_state(server)
        if timing == "after_read":
            show.call("SetCurrentPreviewScene", sceneUuid="Slides")

        command = decide(policy, original, observed, target)
        reply_program = None
        if command is not None:
            # A stale guard and an expired ticket both yield 409. Require the
            # request to pass ticket admission before interpreting that status.
            with patch.object(desk, "dispatch", wraps=desk.dispatch) as dispatch:
                status, response = post(server, "/action", command)
                dispatch.assert_called_once_with(command)
            statuses.append(status)
            if status == 200:
                reply_program = response["program"]
        final = read_state(server)
        return dict(
            case=case,
            timing=timing,
            policy=policy,
            http=statuses,
            observed_program=observed["program"],
            observed_preview=observed["preview"],
            retry_reply_program=reply_program,
            triggers=show.triggers,
            program=final["program"],
            preview=final["preview"],
            outcome=OUTCOMES[final["program"]],
        )


def experiment():
    return [
        trial(case, timing, policy)
        for case in FAULTS
        for timing in TIMINGS
        for policy in POLICIES
    ]


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
