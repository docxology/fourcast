"""Recompute the paper's finite examples. No telemetry, fitted data or OBS access."""

from collections import Counter
from itertools import product
import json
from math import log, log2, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUAL = ROOT / "docs/manuscript"
EXAMPLES = ROOT / "src/fourcast/static/examples"


def entropy(values):
    """Bits in the empirical distribution of an equally weighted finite list."""
    counts = Counter(values)
    total = counts.total()
    if not total:
        raise ValueError("An observation law needs at least one case")
    return sum((n / total) * log2(total / n) for n in counts.values())


def conditional(target, observed):
    return entropy(zip(target, observed, strict=True)) - entropy(observed)


def design_cells(rows):
    """Collapse policies only after verifying that pre-retry evidence agrees."""
    cells = {}
    for r in rows:
        key = r["case"], r["timing"]
        policies = cells.setdefault(key, {})
        if r["policy"] in policies:
            raise ValueError("Duplicate intervention")
        policies[r["policy"]] = (r["http"][0], r["observed_program"], r["observed_preview"])
    if set(cells) != set(product(("dispatch_failure", "refresh_failure"),
                                 ("before_read", "after_read"))):
        raise ValueError("Expected a crossed two-by-two design")
    result = []
    for (fault, timing), pair in sorted(cells.items()):
        if set(pair) != {"both", "program_only"} or pair["both"] != pair["program_only"]:
            raise ValueError("Policies must share evidence at the read")
        status, program, preview = pair["both"]
        result.append(dict(fault=fault, timing=timing, status=status,
                           program=program, preview=preview,
                           eligible=program != "Holding" and preview == "Holding"))
    return result


def channel_table(cells):
    """Exact posterior under the stated uniform design and deterministic likelihood."""
    states = [(r["fault"], r["timing"]) for r in cells]
    target = [r["eligible"] for r in cells]
    channels = {}
    for label, fields in [("status", ("status",)), ("program", ("program",)),
                          ("pair", ("program", "preview"))]:
        observations = [tuple(r[k] for k in fields) for r in cells]
        masses = Counter(observations)
        # For a uniform design q(z|o) is uniform over the preimage of o.
        expected_f = sum(log(len(cells) / masses[o]) for o in observations) / len(cells)
        remaining = conditional(states, observations)
        channels[label] = dict(
            information_bits=entropy(states) - remaining,
            remaining_bits=remaining,
            eligibility_remaining_bits=conditional(target, observations),
            mean_minimum_free_energy_nats=expected_f,
        )
    return channels


def candidate_cues(segments, arrival, delay_min, delay_max, clock_error=0):
    """Intersect a closed source-time interval with half-open scheduled cues (seconds)."""
    if not 0 <= delay_min <= delay_max or clock_error < 0:
        raise ValueError("Use ordered nonnegative delays and a nonnegative clock bound")
    lo, hi = arrival - delay_max - clock_error, arrival - delay_min + clock_error
    start, labels = 0, []
    for cue in segments:
        end = start + 60 * cue["minutes"]
        if lo < end and start <= hi:
            labels.append(cue["label"])
        start = end
    return dict(interval_seconds=[lo, hi], scheduled_candidates=labels)


def paper_information():
    """One draw per catalog entry, independent of its scheduled duration."""
    identities, roles, episodes, runs = [], [], [], []
    for plan in sorted(EXAMPLES.glob("daf-*.json")):
        previous, block = None, 0
        for cue in json.loads(plan.read_text())["segments"]:
            if cue["role"] == "Slides":
                block += previous != "Slides"
                identities.append(int(cue["label"].removeprefix("Deep dive · ").split(" · ")[0]))
                roles.append(cue["role"])
                episodes.append(plan.stem)
                runs.append((plan.stem, block))
            previous = cue["role"]
    if len(set(identities)) != len(identities):
        raise ValueError("Catalog identifiers must be unique for this calculation")
    return dict(entries=len(identities), episodes=len(set(episodes)), runs=len(set(runs)),
                bits_given_role=conditional(identities, roles),
                bits_given_episode=conditional(identities, episodes),
                bits_given_run=conditional(identities, runs))


def product2(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2)] for i in range(2)]


def sequential(rho, first, second):
    """Born probabilities with Lüders updating. Row-major ++, +-, -+, -- in asked order."""
    def outcomes(p):
        return (p, [[int(i == j) - p[i][j] for j in range(2)] for i in range(2)])

    joint = []
    for p, q in product(outcomes(first), outcomes(second)):
        z = product2(q, product2(p, product2(rho, p)))
        joint.append(z[0][0] + z[1][1])
    return joint


def flip_model(first_yes, flip):
    return [first_yes * (1 - flip), first_yes * flip,
            (1 - first_yes) * flip, (1 - first_yes) * (1 - flip)]


def judgments():
    rho = [[0.8, -0.1 / sqrt(3)], [-0.1 / sqrt(3), 0.2]]
    a = [[1, 0], [0, 0]]
    b = [[0.75, sqrt(3) / 4], [sqrt(3) / 4, 0.25]]
    rows = {}
    for order, first, second, first_yes in [("AB", a, b, 0.8), ("BA", b, a, 0.6)]:
        joint = sequential(rho, first, second)
        rows[order] = dict(projective=joint, classical=flip_model(first_yes, 0.25),
                           disagreement=joint[1] + joint[2], second_yes=joint[0] + joint[2])
    return rows


def disagreement_checks():
    """Necessary bounds on disagreement for binary projectors with a common state."""
    result = []
    for a, b, d in [(0.8, 0.6, 0.25), (0.9, 0.1, 0.1), (0.99, 0.5, 0.3)]:
        center = a + b - 2 * a * b
        radius = 2 * sqrt(a * (1-a) * b * (1-b))
        result.append(dict(a=a, b=b, disagreement=d, variance_floor=(a-b)**2,
                           lower=center-radius, upper=center+radius))
    return result


def examples():
    cells = design_cells(json.loads((MANUAL / "intervention.json").read_text()))
    episode = json.loads((EXAMPLES / "daf-01.json").read_text())
    return dict(
        design=dict(weight="one quarter per fault and timing combination",
                    cells=cells, channels=channel_table(cells)),
        schedule=paper_information(),
        hypothetical_chat=candidate_cues(episode["segments"], 485, 2, 8),
        synthetic_judgments=judgments(),
        disagreement_tests=disagreement_checks(),
    )


if __name__ == "__main__":
    print(json.dumps(examples(), indent=2, ensure_ascii=False))
