"""Rigid-plate v2: unknown boot heading, sample age, holds, drift, and identifiability.

The pod reports yaw(heading + drift) * plate * mount * fusion_error, with gravity shared with the
optical world, so the unknown world rotation is a yaw about vertical (Z). The estimator fits clock
offset, heading and mount together on one motion and is scored on a different multi-axis holdout.
"""

import argparse
import bisect
import hashlib
import json
import math
import random
from pathlib import Path
from typing import NamedTuple

import fixture
from fixture import angle_deg, axis_angle, inverse, multiply
from sweep import loss_mask

OPTICAL_HZ = fixture.OPTICAL_HZ
SEND_PERIOD_S = 0.03125
UP = (0, 0, 1)
SEARCH_LIMIT_MS = 150
INCREMENT_LAG = 8
REFINE_ROUNDS = 3
SIGMA_REF_DEG = 0.1
SD_CAP = 1e6
FIT_START_S = 0.25
HOLDOUT_GAP_S = 0.5
HOLDOUT_DURATION_S = 4
MOTIONS = ("vertical_steady", "vertical_reversals", "horizontal_reversals", "multiaxis")
PIPELINES = ("stock", "flagged", "decode_stamp")
RECOVERY_LIMITS = {
    "offset_abs_error_ms": 2.0,
    "heading_error_deg": 0.5,
    "mount_geodesic_error_deg": 0.5,
    "heldout_rmse_deg": 2.0,
}
IDENTIFIABILITY_LIMITS = {"sd_offset_ms": 2.0, "sd_heading_deg": 0.5, "sd_mount_deg": 0.5}


class Profile(NamedTuple):
    timing: str
    chip_hz: tuple
    decode_ms: tuple
    stall_ms: float
    stall_period_s: float
    stall_jitter_s: float
    clock_ppm: float
    loss_fraction: float
    mean_burst_frames: float
    drift_deg_per_min: float
    fusion_sigma_deg: float
    fusion_tau_s: float
    optical_noise_deg: float


# Pre-pilot assumptions. "moderate" follows ml_mesquite configs/default.yaml; "stress" uses its sweep
# extremes, v1's stress clock and loss, and the single-pod -2 deg/min static-hold observation.
PROFILES = {
    "ideal": Profile("direct", (55, 55), (0, 0), 0, 3, 0.5, 0, 0, 1, 0, 0, 1, 0),
    "moderate": Profile("pod", (50.1, 60), (0, 11), 0, 3, 0.5, 50, 0.02, 3, 0.2, 0.5, 1.0, 0.05),
    "stress": Profile("pod", (50.1, 60), (0, 11), 100, 3, 0.5, 500, 0.15, 6, 2.0, 1.0, 2.0, 0.15),
}


def yaw(angle):
    return axis_angle(UP, angle)


def wrap_deg(angle):
    return (angle + 180) % 360 - 180


def rotvec(q):
    """Rotation vector in degrees, shortest-path."""
    w, x, y, z = q
    if w < 0:
        w, x, y, z = -w, -x, -y, -z
    s = math.sqrt(x*x + y*y + z*z)
    if s < 1e-15:
        return 0.0, 0.0, 0.0
    scale = 2 * math.degrees(math.atan2(s, w)) / s
    return x * scale, y * scale, z * scale


def exp_deg(v):
    angle = math.sqrt(sum(c*c for c in v))
    return (1.0, 0.0, 0.0, 0.0) if angle == 0 else axis_angle(v, angle)


def calibration_pose(motion, t):
    swing = 65 * math.sin(1.7 * t) + 18 * math.sin(3.1 * t)
    if motion == "vertical_steady":
        return yaw(100 * t)
    if motion == "vertical_reversals":
        return yaw(swing)
    if motion == "horizontal_reversals":
        return axis_angle((1, 0, 0), swing)
    if motion == "multiaxis":
        return fixture.plate_pose("multiaxis", t)
    raise ValueError(f"Unknown motion: {motion}")


def holdout_pose(t):
    """A multi-axis motion distinct from every calibration motion."""
    turn = yaw(50 * math.sin(1.1 * t + 0.4))
    pitch = axis_angle((0, 1, 0), 35 * math.sin(2.5 * t + 1.0))
    roll = axis_angle((1, 0, 0), 40 * math.sin(1.9 * t + 2.0))
    return multiply(multiply(turn, pitch), roll)


class Clock(NamedTuple):
    """Logger stamp = t + ppm * (t - mid) - offset; the fitted offset maps stamps back to true time."""
    offset_s: float
    ppm: float
    mid_s: float

    def stamp(self, t):
        return t + self.ppm * 1e-6 * (t - self.mid_s) - self.offset_s

    def true_time(self, stamp):
        return (stamp + self.offset_s + self.ppm * 1e-6 * self.mid_s) / (1 + self.ppm * 1e-6)


def stall_windows(profile, rng, t_lo, t_hi):
    if profile.stall_ms <= 0:
        return []
    windows = []
    k = 1
    while t_lo + k * profile.stall_period_s < t_hi:
        start = t_lo + k * profile.stall_period_s + rng.uniform(-profile.stall_jitter_s, profile.stall_jitter_s)
        windows.append((start, start + profile.stall_ms / 1000))
        k += 1
    return windows


def pod_stream(profile, pipeline, clock, seeds, t_lo, t_hi):
    """Logger rows (stamp, sample index) plus true sample and decode times, per Danyal's timing model."""
    if pipeline not in PIPELINES:
        raise ValueError(f"Unknown pipeline: {pipeline}")
    if profile.timing == "direct":
        stamps = [clock.stamp(t_lo) + j * SEND_PERIOD_S
                  for j in range(int((t_hi - t_lo) / SEND_PERIOD_S))]
        samples = [clock.true_time(s) for s in stamps]
        return [(s, j, True) for j, s in enumerate(stamps)], samples, samples

    chip = random.Random(seeds["chip"])
    rate = chip.uniform(*profile.chip_hz)
    phase = chip.uniform(0, 1 / rate)
    samples = [t_lo + phase + n / rate for n in range(int((t_hi - t_lo) * rate))]
    decode_rng = random.Random(seeds["decode"])
    decodes = [t + decode_rng.uniform(*profile.decode_ms) / 1000 for t in samples]
    for a, b in stall_windows(profile, random.Random(seeds["stall"]), t_lo, t_hi):
        after = None
        for n, d in enumerate(decodes):
            if a <= d < b:
                decodes[n] = b
            elif d >= b and after is None:
                after = n
        if after is not None:
            decodes[after] = max(decodes[after], b + 0.001)

    first_stamp = clock.stamp(t_lo + 0.5) + chip.uniform(0, SEND_PERIOD_S)
    sends = []
    j = 0
    while clock.true_time(first_stamp + j * SEND_PERIOD_S) < t_hi:
        sends.append(first_stamp + j * SEND_PERIOD_S)
        j += 1
    lost = loss_mask(len(sends), random.Random(seeds["radio"]), profile.loss_fraction,
                     profile.mean_burst_frames)

    sent = [bisect.bisect_right(decodes, clock.true_time(s)) - 1 for s in sends]
    decode_stamps = [clock.stamp(d) for d in decodes]
    return logger_rows(sends, sent, lost, decode_stamps, pipeline), samples, decodes


def logger_rows(send_stamps, sent_index, lost, decode_stamps, pipeline):
    """(stamp, sample index, new_to_logger) rows as the logger sees them.

    Freshness compares with the last *received* sample, as ml_mesquite step0 does: a resend whose first
    transmission was lost is new to the logger.
    """
    rows = []
    last_received = None
    for stamp, index, missing in zip(send_stamps, sent_index, lost):
        if missing:
            if pipeline == "stock" and last_received is not None:
                rows.append((math.floor(stamp * 1000) / 1000, last_received, False))
            continue
        new = index != last_received
        last_received = index
        if pipeline == "stock" or new:
            when = decode_stamps[index] if pipeline == "decode_stamp" else stamp
            rows.append((math.floor(when * 1000) / 1000, index, new))
    return rows


def fusion_errors(profile, samples, seed):
    if profile.fusion_sigma_deg == 0:
        return [(0.0, 0.0, 0.0)] * len(samples)
    rng = random.Random(seed)
    state = [rng.gauss(0, profile.fusion_sigma_deg) for _ in range(3)]
    errors = [tuple(state)]
    for previous, current in zip(samples, samples[1:]):
        keep = math.exp(-(current - previous) / profile.fusion_tau_s)
        spread = profile.fusion_sigma_deg * math.sqrt(1 - keep * keep)
        state = [keep * value + spread * rng.gauss(0, 1) for value in state]
        errors.append(tuple(state))
    return errors


def heading_from_increments(refs, obs):
    """Closed-form yaw aligning world-frame rotation increments (rotation part of AX = XB)."""
    sx = sy = 0.0
    for i in range(len(refs) - INCREMENT_LAG):
        a = rotvec(multiply(refs[i + INCREMENT_LAG], inverse(refs[i])))
        b = rotvec(multiply(obs[i + INCREMENT_LAG], inverse(obs[i])))
        sy += a[0] * b[1] - a[1] * b[0]
        sx += a[0] * b[0] + a[1] * b[1]
    return math.degrees(math.atan2(sy, sx))


def heading_given_mount(refs, obs, mount):
    """Chordal-optimal yaw for obs ~ yaw * ref * mount."""
    sin_sum = cos_sum = 0.0
    for ref, ob in zip(refs, obs):
        w, x, y, z = multiply(ob, inverse(multiply(ref, mount)))
        sin_sum += 4 * w * z
        cos_sum += 2 - 2 * x * x - 2 * y * y - 4 * z * z
    return math.degrees(math.atan2(sin_sum, cos_sum))


def fit_given_offset(optical, rows, offset_ms):
    stamps, obs = zip(*rows)
    refs = [fixture.optical_at(optical, s + offset_ms / 1000) for s in stamps]
    heading = heading_from_increments(refs, obs)
    for _ in range(REFINE_ROUNDS):
        mount = fixture.fit_mount([multiply(yaw(heading), r) for r in refs], obs)
        heading = heading_given_mount(refs, obs, mount)
    rotated = [multiply(yaw(heading), r) for r in refs]
    mount = fixture.fit_mount(rotated, obs)
    return fixture.rms_error(rotated, obs, mount), offset_ms, heading, mount


def fit_offset_heading_mount(optical, rows):
    coarse = [fit_given_offset(optical, rows, d) for d in range(-SEARCH_LIMIT_MS, SEARCH_LIMIT_MS + 1, 5)]
    best = min(coarse, key=lambda r: (r[0], r[1]))
    for radius_ms, step_ms in ((5, 1), (1, 0.1)):
        center = best[1]
        count = round(radius_ms / step_ms)
        candidates = [round(center + i * step_ms, 4) for i in range(-count, count + 1)]
        best = min((fit_given_offset(optical, rows, d) for d in candidates if abs(d) <= SEARCH_LIMIT_MS),
                   key=lambda r: (r[0], r[1]))
    coarse_floor = min(r[0] for r in coarse)
    close = [r[1] for r in coarse if r[0] <= coarse_floor + fixture.AMBIGUITY_RMSE_DEG]
    return best, max(close) - min(close)


def residuals(optical, rows, offset_ms, heading, mount):
    out = []
    turn = yaw(heading)
    for stamp, ob in rows:
        predicted = multiply(multiply(turn, fixture.optical_at(optical, stamp + offset_ms / 1000)), mount)
        out.extend(rotvec(multiply(inverse(predicted), ob)))
    return out


def symmetric_eigen(matrix, sweeps=60):
    """Jacobi eigen-decomposition; returns eigenvalues and column eigenvectors."""
    n = len(matrix)
    a = [row[:] for row in matrix]
    v = [[float(i == j) for j in range(n)] for i in range(n)]
    for _ in range(sweeps):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if off <= 1e-30 * max(sum(a[i][i] ** 2 for i in range(n)), 1e-300):
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if a[p][q] == 0:
                    continue
                theta = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = (1 if theta >= 0 else -1) / (abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(n):
                    a[k][p], a[k][q] = c * a[k][p] - s * a[k][q], s * a[k][p] + c * a[k][q]
                for k in range(n):
                    a[p][k], a[q][k] = c * a[p][k] - s * a[q][k], s * a[p][k] + c * a[q][k]
                for k in range(n):
                    v[k][p], v[k][q] = c * v[k][p] - s * v[k][q], s * v[k][p] + c * v[k][q]
    return [a[i][i] for i in range(n)], v


def identifiability(optical, rows, offset_ms, heading, mount):
    """Local Fisher information at white noise SIGMA_REF_DEG per axis: (offset, heading, 3 mount axes)."""
    steps = (0.5, 0.05, 0.05, 0.05, 0.05)

    def evaluate(delta):
        d_offset, d_heading, *d_mount = delta
        return residuals(optical, rows, offset_ms + d_offset, heading + d_heading,
                         multiply(mount, exp_deg(d_mount)))

    columns = []
    for k, h in enumerate(steps):
        plus = [0.0] * 5
        minus = [0.0] * 5
        plus[k], minus[k] = h, -h
        columns.append([(p - m) / (2 * h) for p, m in zip(evaluate(plus), evaluate(minus))])
    info = [[sum(x * y for x, y in zip(ci, cj)) for cj in columns] for ci in columns]
    values, vectors = symmetric_eigen(info)
    floor = max(values) * 1e-14
    variance = [
        sum(SIGMA_REF_DEG ** 2 * vectors[i][k] ** 2 / max(values[k], floor) for k in range(5))
        for i in range(5)
    ]
    sd = [min(math.sqrt(x), SD_CAP) for x in variance]
    weakest = min(range(5), key=lambda k: values[k])
    return {
        "sd_offset_ms": sd[0],
        "sd_heading_deg": sd[1],
        "sd_mount_deg": max(sd[2:]),
        "weakest_direction": [round(vectors[i][weakest], 4) for i in range(5)],
        "information_condition": max(values) / max(min(values), floor),
    }


def run_trial(motion, fit_duration, profile_name, pipeline, offset_ms, mount_deg, heading_deg, seed,
              mount_axis=None):
    profile = PROFILES[profile_name]
    fit_end = FIT_START_S + fit_duration
    mid = FIT_START_S + fit_duration / 2
    holdout_start = fit_end + HOLDOUT_GAP_S
    holdout_end = holdout_start + HOLDOUT_DURATION_S
    boundary = fit_end + HOLDOUT_GAP_S / 2
    ppm = profile.clock_ppm * (1 if seed % 2 else -1)
    drift = profile.drift_deg_per_min * (1 if (seed // 2) % 2 else -1)
    seeds = {name: seed + 10000 * k for k, name in
             enumerate(("mount", "chip", "decode", "stall", "radio", "fusion", "optical"), start=1)}
    if mount_axis is None:
        rng = random.Random(seeds["mount"])
        mount_axis = [rng.uniform(-1, 1) for _ in range(3)]
    mount = axis_angle(mount_axis, mount_deg)
    clock = Clock(offset_ms / 1000, ppm, mid)

    def plate(t):
        return calibration_pose(motion, t) if t < boundary else holdout_pose(t)

    optical_rng = random.Random(seeds["optical"])
    optical = [fixture.perturb_pose(plate(i / OPTICAL_HZ), optical_rng, profile.optical_noise_deg)
               for i in range(round((holdout_end + 0.5) * OPTICAL_HZ) + 1)]
    rows, samples, _ = pod_stream(profile, pipeline, clock, seeds, -1.0, holdout_end + 0.5)
    errors = fusion_errors(profile, samples, seeds["fusion"])

    def observed(n):
        t = samples[n]
        world = yaw(heading_deg + drift * (t - mid) / 60)
        return multiply(multiply(multiply(world, plate(t)), mount), exp_deg(errors[n]))

    cache = {}
    fit, holdout, fit_meta, holdout_new, holdout_ids = [], [], [], [], []
    for stamp, n, new in rows:
        if FIT_START_S <= stamp <= fit_end:
            fit.append((stamp, cache.setdefault(n, observed(n))))
            fit_meta.append((samples[n] - stamp, clock.true_time(stamp) - samples[n], not new))
        elif holdout_start <= stamp <= holdout_end:
            holdout.append((stamp, cache.setdefault(n, observed(n))))
            holdout_new.append(new)
            holdout_ids.append(n)
    holdout_ticks = HOLDOUT_DURATION_S / SEND_PERIOD_S
    common = [row for row, new in zip(holdout, holdout_new) if new]
    common_ids = [n for n, new in zip(holdout_ids, holdout_new) if new]

    def oracle_rmse(ids):
        """True acquisition time, true mount, true heading at that instant (with drift); noisy optical."""
        squared = []
        for n in ids:
            t = samples[n]
            truth = multiply(multiply(yaw(heading_deg + drift * (t - mid) / 60), fixture.optical_at(optical, t)), mount)
            squared.append(angle_deg(truth, cache[n]) ** 2)
        return math.sqrt(sum(squared) / len(squared))

    row = {
        "motion": motion, "fit_duration_s": fit_duration, "profile": profile_name, "pipeline": pipeline,
        "seed": seed, "injected_offset_ms": offset_ms, "clock_rate_ppm": ppm,
        "drift_deg_per_min": drift, "true_heading_deg": heading_deg, "mount_deg": mount_deg,
        "mount_axis": fixture.normalize(mount_axis),
        "fit_rows": len(fit), "holdout_rows": len(holdout),
        "fit_stale_fraction": sum(m[2] for m in fit_meta) / max(len(fit_meta), 1),
        "holdout_served_fraction": len(holdout) / holdout_ticks,
        "holdout_new_fraction": len(common) / holdout_ticks,
    }
    if len(fit) < 16 or len(holdout) < 16:
        return dict(row, status="insufficient_samples", accurate=False, identifiable=False, recovered=False)

    effective_offset = 1000 * sum(m[0] for m in fit_meta) / len(fit_meta)
    ages = sorted(1000 * m[1] for m in fit_meta)
    (calibration_rmse, offset_fit, heading_fit, mount_fit), span = fit_offset_heading_mount(optical, fit)
    turn = yaw(heading_fit)

    def holdout_rmse(rows_):
        refs = [multiply(turn, fixture.optical_at(optical, s + offset_fit / 1000)) for s, _ in rows_]
        return fixture.rms_error(refs, [q for _, q in rows_], mount_fit)

    scores = {
        "offset_abs_error_ms": abs(offset_fit - effective_offset),
        "heading_error_deg": abs(wrap_deg(heading_fit - heading_deg)),
        "mount_geodesic_error_deg": angle_deg(mount, mount_fit),
        "heldout_rmse_deg": holdout_rmse(holdout),
    }
    ident = identifiability(optical, fit, offset_fit, heading_fit, mount_fit)
    accurate = all(scores[k] <= v for k, v in RECOVERY_LIMITS.items())
    identifiable = all(ident[k] <= v for k, v in IDENTIFIABILITY_LIMITS.items())
    common_rmse = holdout_rmse(common) if common else None
    oracle = oracle_rmse(common_ids) if common else None
    return dict(row, **scores, **ident, status="scored",
                heldout_common_rmse_deg=common_rmse,
                oracle_common_rmse_deg=oracle,
                excess_common_rmse_deg=common_rmse - oracle if common else None,
                effective_offset_ms=effective_offset, fitted_offset_ms=offset_fit,
                fitted_heading_deg=heading_fit, calibration_rmse_deg=calibration_rmse,
                near_min_offset_span_ms=span,
                sample_age_mean_ms=sum(ages) / len(ages), sample_age_p95_ms=ages[int(0.95 * (len(ages) - 1))],
                accurate=accurate, identifiable=identifiable, recovered=accurate and identifiable)


CHECK_AXIS = (1, 2, -1)
CHECK_OFFSETS_MS = (-61.73, 12.34, 37.31, 88.96)
CHECK_HEADINGS_DEG = (123.4, -47.0, 171.2, -9.6)


RESEND_CASE = {
    # ticks:          0      1 (lost)  2 (resend of 1)  3      4 (pod hold of 2)
    "send_stamps": (0.0, 0.03125, 0.0625, 0.09375, 0.125),
    "sent_index": (0, 1, 1, 2, 2),
    "lost": (False, True, False, False, False),
    "decode_stamps": (0.0, 0.02, 0.05),
}
RESEND_EXPECTED = {
    "stock": [(0.0, 0, True), (0.031, 0, False), (0.062, 1, True), (0.093, 2, True), (0.125, 2, False)],
    "flagged": [(0.0, 0, True), (0.062, 1, True), (0.093, 2, True)],
    "decode_stamp": [(0.0, 0, True), (0.02, 1, True), (0.05, 2, True)],
}


def check_resend_after_loss():
    """Regression: a resend whose first transmission was lost is the logger's first copy, so it is kept."""
    return {pipeline: logger_rows(*RESEND_CASE.values(), pipeline) for pipeline in PIPELINES}


def check():
    """Ideal-data gate before any sweep: vertical motion must expose the ambiguity; others must recover."""
    failures = []
    resend = check_resend_after_loss()
    if resend != RESEND_EXPECTED:
        failures.append({"case": "resend_after_loss", "got": resend, "expected": RESEND_EXPECTED})
    results = []
    for motion in MOTIONS:
        for offset, heading in zip(CHECK_OFFSETS_MS, CHECK_HEADINGS_DEG):
            results.append(run_trial(motion, 12, "ideal", "stock", offset, 14, heading, seed=1,
                                     mount_axis=CHECK_AXIS))
    for r in results:
        if r["oracle_common_rmse_deg"] > 0.01:
            ok = False
        elif r["motion"] in ("horizontal_reversals", "multiaxis"):
            ok = (r["identifiable"] and r["offset_abs_error_ms"] <= 0.1 and r["heading_error_deg"] <= 0.01
                  and r["mount_geodesic_error_deg"] <= 0.01 and r["heldout_rmse_deg"] <= 0.01)
        elif r["motion"] == "vertical_reversals":
            ok = not r["identifiable"] and r["sd_heading_deg"] >= 10 and r["offset_abs_error_ms"] <= 0.1
        else:
            ok = not r["identifiable"] and r["sd_heading_deg"] >= 10 and r["sd_offset_ms"] >= 10
        if not ok:
            failures.append(r)
    return results, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    results, failures = check()
    output = json.dumps({
        "source_sha256": {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                          for name in ("fixture.py", "sweep.py", "fixture_v2.py")},
        "resend_after_loss": "pass" if not any(f.get("case") for f in failures) else "FAIL",
        "results": results,
        "failures": len(failures),
    }, indent=2, allow_nan=False) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(output)
    print(output, end="")
    if failures:
        raise SystemExit(f"{len(failures)} check case(s) failed")


if __name__ == "__main__":
    main()
