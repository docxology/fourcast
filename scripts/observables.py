"""Recompute the paper's finite examples. No FourCast telemetry, fitted data or OBS access."""

from collections import Counter
from itertools import product
import json
from math import isfinite, log, log2, sqrt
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


def erasure(cells, opening_yes, opening_no, holding):
    """Enumerate a noisy Preview channel. Program survives in every cell."""
    rates = (opening_yes, opening_no, holding)
    if any(type(x) not in (float, int) or not 0 <= x <= 1 for x in rates):
        raise ValueError("Use probabilities")
    joint = {}
    for i, cell in enumerate(cells):
        loss = holding if cell["program"] == "Holding" else opening_yes if cell["eligible"] else opening_no
        for signal, chance in [(None, loss), (cell["preview"], 1-loss)]:
            if chance:
                group = joint.setdefault((cell["program"], signal), Counter())
                group[i] += chance / len(cells)
    missing = error = h_z = h_d = h_o = 0.0
    for (_, preview), weights in joint.items():
        mass = weights.total()
        yes = sum(w for i, w in weights.items() if cells[i]["eligible"])
        no = mass - yes
        if preview is None:
            missing += mass
        error += min(yes, no)
        h_z += sum(w*log2(mass/w) for w in weights.values())
        h_d += sum(w*log2(mass/w) for w in (yes, no) if w)
        h_o -= mass * log2(mass)
    return dict(conditional_losses=rates, missing=missing, error=error,
                information_bits=log2(len(cells))-h_z, eligibility_remaining_bits=h_d,
                entropy_bits=h_o, mean_minimum_free_energy_nats=h_o*log(2))


def participation(visual, caption, spoken, deadline):
    """One receiver clock in seconds. Never infer zero overlap from an absent read."""
    if any(x is None for x in (visual, caption, spoken, deadline)):
        return None
    v0, v1 = visual
    c0, c1 = caption
    if (not all(isfinite(x) for x in (v0, v1, c0, c1, spoken, deadline))
            or v1 < v0 or c1 < c0):
        raise ValueError("Use finite ordered times")
    return dict(visual=visual, caption=caption, spoken=spoken, deadline=deadline,
                delay=c0-spoken, joint_seconds=max(0, min(v1, c1, deadline)-max(v0, c0)))


def receiver_cases():
    return [participation((54, end), (start, start+3), 58, 61)
            for end, start in [(60, 59), (60, 60), (62, 60)]]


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


def sequence_law(rho, *questions):
    """Born probabilities after successive Lüders updates, in asked order."""
    def outcomes(p):
        return (p, [[int(i == j) - p[i][j] for j in range(2)] for i in range(2)])

    joint = []
    for path in product(*(outcomes(probe) for probe in questions)):
        z = rho
        for p in path:
            z = product2(p, product2(z, p))
        joint.append(z[0][0] + z[1][1])
    return joint


def sequential(rho, first, second):
    """Pair probabilities in the order ++, +-, -+, --."""
    return sequence_law(rho, first, second)


def flip_model(first_yes, flip):
    return [first_yes * (1 - flip), first_yes * flip,
            (1 - first_yes) * flip, (1 - first_yes) * (1 - flip)]


def probes():
    rho = [[0.8, -0.1 / sqrt(3)], [-0.1 / sqrt(3), 0.2]]
    a = [[1, 0], [0, 0]]
    b = [[0.75, sqrt(3) / 4], [sqrt(3) / 4, 0.25]]
    return rho, a, b


def judgments():
    rho, a, b = probes()
    rows = {}
    for order, first, second, first_yes in [("AB", a, b, 0.8), ("BA", b, a, 0.6)]:
        joint = sequential(rho, first, second)
        rows[order] = dict(projective=joint, classical=flip_model(first_yes, 0.25),
                           disagreement=joint[1] + joint[2], second_yes=joint[0] + joint[2])
    return rows


def repeat_predictions():
    """Enumerate three reports in asked order. A cache reuses the first report."""
    result = {}
    rho, a, b = probes()
    pairs = judgments()
    for order, first, second in (("AB", a, b), ("BA", b, a)):
        triple = sequence_law(rho, first, second, first)
        table = {}
        for i, j, k in product(range(2), repeat=3):
            label = "".join("+-"[v] for v in (i, j, k))
            mass = pairs[order]["classical"][2*i+j]
            table[label] = dict(projective=triple[4*i+2*j+k],
                                memoryless=mass*(0.75 if j == k else 0.25),
                                cached=mass*int(i == k))
        result[order+order[0]] = table
    return result


def disagreement_checks():
    """Necessary bounds on disagreement for binary projectors with a common state."""
    result = []
    for a, b, d in [(0.8, 0.6, 0.25), (0.9, 0.1, 0.1), (0.99, 0.5, 0.3)]:
        center = a + b - 2 * a * b
        radius = 2 * sqrt(a * (1-a) * b * (1-b))
        result.append(dict(a=a, b=b, disagreement=d, variance_floor=(a-b)**2,
                           lower=center-radius, upper=center+radius))
    return result


def illustrative_audio():
    """Construct pairs for a fixed -6 dB gain without filters. No physical input."""
    def pair(dbfs):
        return None if dbfs is None else [dbfs, dbfs - 6]
    return dict(gain_db=-6, microphone=[pair(-12), pair(-44)],
                guest=[pair(None), pair(-10)], desktop=[pair(None), pair(-10)])


def examples():
    cells = design_cells(json.loads((MANUAL / "intervention.json").read_text()))
    episode = json.loads((EXAMPLES / "daf-01.json").read_text())
    triples = repeat_predictions()
    chat = candidate_cues(episode["segments"], 485, 2, 8)
    chat["minutes_seconds"] = [divmod(t, 60) for t in chat["interval_seconds"]]
    return dict(
        design=dict(weight="one quarter per fault and timing combination",
                    cells=cells, channels=channel_table(cells)),
        schedule=paper_information(),
        illustrative_audio=illustrative_audio(),
        reported_values={
            "ebu128": dict(series="EBU R", number=128, version="5.0",
                           url="https://tech.ebu.ch/publications/r128/"),
            "thompson2026": dict(locator="section 4.3.1", doi="10.1145/3797867.3829032",
                                 tv_sync=5.09, tv_delayed=3.66, asr_sync=5.20, asr_delayed=4.81),
            "busemeyer2017": dict(locator="abstract", doi="10.1371/journal.pone.0187733",
                                   participants=325),
        },
        noisy_preview=[erasure(cells, *p) for p in ((0, 0, 0), (0.5, 0.5, 0.5),
                                                     (1, 0, 0.5), (1, 1, 1))],
        hypothetical_receivers=receiver_cases(),
        repeated_judgments=triples,
        repeat_agreement=sum(row["projective"] for label, row in triples["ABA"].items()
                             if label[0] == label[2]),
        probes=probes(),
        hypothetical_chat=chat,
        synthetic_judgments=judgments(),
        disagreement_tests=disagreement_checks(),
    )


if __name__ == "__main__":
    print(json.dumps(examples(), indent=2, ensure_ascii=False))
