"""Run one cell of the standalone Mesquite rigid-plate sensitivity sweep."""

import argparse
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path
from typing import NamedTuple

import fixture


class Profile(NamedTuple):
    clock_rate_ppm: float
    timestamp_jitter_ms: float
    loss_fraction: float
    mean_burst_frames: float
    pod_noise_deg: float
    optical_noise_deg: float


# Hypothetical stress settings, to be replaced or bracketed by the hardware pilot.
PROFILES = {
    "ideal": Profile(0, 0, 0, 1, 0, 0),
    "moderate": Profile(100, 1, 0.05, 3, 0.10, 0.05),
    "stress": Profile(500, 4, 0.15, 6, 0.35, 0.15),
}
FIT_DURATIONS_S = (6, 12, 24)
OFFSETS_MS = (-75, 0, 75)
MOUNT_ANGLES_DEG = (0, 10, 20)
SEEDS = (101, 102, 103, 104, 105, 106)
CELLS = tuple(itertools.product(fixture.MOTIONS, FIT_DURATIONS_S, PROFILES))
TRIALS = tuple(itertools.product(OFFSETS_MS, MOUNT_ANGLES_DEG, SEEDS))
FIT_START_S = 0.25
HOLDOUT_GAP_S = 0.5
HOLDOUT_DURATION_S = 4
RECOVERY_LIMITS = {
    "offset_abs_error_ms": 2.0,
    "mount_geodesic_error_deg": 0.5,
    "heldout_rmse_deg": 2.0,
}


def source_hashes():
    path = Path(__file__).resolve()
    return {
        name: hashlib.sha256(path.with_name(name).read_bytes()).hexdigest()
        for name in ("fixture.py", "sweep.py", "summarize.py", "sweep.sbatch")
    }


def loss_mask(count, rng, fraction, burst_length):
    """Two-state loss process initialized at its stationary loss fraction."""
    if fraction == 0:
        return [False] * count
    recover = 1 / burst_length
    start_loss = fraction * recover / (1 - fraction)
    lost = rng.random() < fraction
    mask = []
    for _ in range(count):
        mask.append(lost)
        draw = rng.random()
        lost = draw >= recover if lost else draw < start_loss
    return mask


def run_trial(cell, trial):
    motion, fit_duration, profile_name = cell
    offset_ms, mount_deg, seed = trial
    profile = PROFILES[profile_name]
    signed_ppm = profile.clock_rate_ppm * (1 if seed % 2 else -1)
    fit_end = FIT_START_S + fit_duration
    fit_mid = FIT_START_S + fit_duration / 2
    holdout_start = fit_end + HOLDOUT_GAP_S
    holdout_end = holdout_start + HOLDOUT_DURATION_S
    optical_count = round((holdout_end + 0.25) * fixture.OPTICAL_HZ) + 1
    sample_count = round((holdout_end - FIT_START_S) * fixture.POD_HZ)
    mount_rng = random.Random(seed)
    axis = [mount_rng.uniform(-1, 1) for _ in range(3)]
    mount = fixture.axis_angle(axis, mount_deg)
    optical_rng = random.Random(seed + 10000)
    pod_rng = random.Random(seed + 20000)
    jitter_rng = random.Random(seed + 30000)
    radio_rng = random.Random(seed + 40000)
    optical = [
        fixture.perturb_pose(fixture.plate_pose(motion, i / fixture.OPTICAL_HZ),
                             optical_rng, profile.optical_noise_deg)
        for i in range(optical_count)
    ]
    mask = loss_mask(sample_count, radio_rng, profile.loss_fraction, profile.mean_burst_frames)
    fit = []
    holdout = []
    for index, lost in enumerate(mask):
        t = FIT_START_S + index / fixture.POD_HZ
        jitter = max(-3, min(3, jitter_rng.gauss(0, 1))) * profile.timestamp_jitter_ms
        true_time = t + (offset_ms + jitter) / 1000 + signed_ppm * 1e-6 * (t - fit_mid)
        pose = fixture.plate_pose(motion, true_time)
        observed = fixture.perturb_pose(fixture.multiply(pose, mount), pod_rng, profile.pod_noise_deg)
        if lost:
            continue
        if t < fit_end:
            fit.append((t, observed))
        if t >= holdout_start:
            holdout.append((t, observed))

    row = {
        "offset_ms": offset_ms,
        "clock_rate_ppm": signed_ppm,
        "mount_deg": mount_deg,
        "mount_axis": fixture.normalize(axis),
        "seed": seed,
        "fit_samples": len(fit),
        "fit_coverage": len(fit) / (fit_duration * fixture.POD_HZ),
        "holdout_samples": len(holdout),
        "holdout_coverage": len(holdout) / (HOLDOUT_DURATION_S * fixture.POD_HZ),
    }
    if len(fit) < 16 or len(holdout) < 16:
        return dict(row, status="insufficient_samples", recovered=False)

    calibration_rmse, fitted_offset, fitted_mount, span = fixture.fit_offset_and_mount(optical, fit)
    times, observations = zip(*holdout)
    references = [fixture.optical_at(optical, t + fitted_offset / 1000) for t in times]
    scores = {
        "offset_abs_error_ms": abs(fitted_offset - offset_ms),
        "mount_geodesic_error_deg": fixture.angle_deg(mount, fitted_mount),
        "heldout_rmse_deg": fixture.rms_error(references, observations, fitted_mount),
    }
    return dict(row, **scores, status="scored",
                fitted_offset_ms=fitted_offset, calibration_rmse_deg=calibration_rmse,
                near_min_offset_span_ms=span,
                recovered=all(scores[key] <= limit for key, limit in RECOVERY_LIMITS.items()))


def cell_document(index, trial_limit=None):
    cell = CELLS[index]
    return {
        "schema": 1,
        "task": index,
        "motion": cell[0],
        "fit_duration_s": cell[1],
        "profile": cell[2],
        "profile_settings": PROFILES[cell[2]]._asdict(),
        "recovery_limits": RECOVERY_LIMITS,
        "source_sha256": source_hashes(),
        "python_version": sys.version.split()[0],
        "trials": [run_trial(cell, case) for case in TRIALS[:trial_limit]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, choices=range(len(CELLS)), required=True)
    parser.add_argument("--limit", type=int, choices=range(1, len(TRIALS) + 1))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    document = cell_document(args.task, args.limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(document, handle, indent=2, allow_nan=False)
        handle.write("\n")
    print(f"Task {args.task} {CELLS[args.task]}: {len(document['trials'])} trials written")


if __name__ == "__main__":
    main()
