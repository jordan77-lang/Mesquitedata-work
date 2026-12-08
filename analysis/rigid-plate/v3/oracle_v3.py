"""Score v2 fits against a matched-sample acquisition-time oracle."""

import argparse
import hashlib
import json
import math
import random
from pathlib import Path

import fixture_v2 as v2
import sweep_v2 as grid


V3_SOURCES = ("oracle_v3.py", "summarize_v3.py", "sweep_v3.sbatch")


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def source_hashes():
    return {**grid.source_hashes(),
            **{name: sha256(Path(__file__).with_name(name).read_bytes()) for name in V3_SOURCES}}


def trial_key(row):
    return row["injected_offset_ms"], row["mount_deg"], row["seed"]


def score_trial(archived):
    """Retain v2's fit and score both predictions on exactly the same fresh IDs."""
    duration = archived["fit_duration_s"]
    end_fit = v2.FIT_START_S + duration
    midpoint = v2.FIT_START_S + duration / 2
    boundary = end_fit + v2.HOLDOUT_GAP_S / 2
    start = end_fit + v2.HOLDOUT_GAP_S
    end = start + v2.HOLDOUT_DURATION_S
    profile = v2.PROFILES[archived["profile"]]
    clock = v2.Clock(archived["injected_offset_ms"] / 1000, archived["clock_rate_ppm"], midpoint)
    seed = archived["seed"]
    streams = ("mount", "chip", "decode", "stall", "radio", "fusion", "optical")
    seeds = {name: seed + 10000 * i for i, name in enumerate(streams, start=1)}
    active = ("stock",) if archived["profile"] == "ideal" else v2.PIPELINES
    current = archived["pipeline"]
    shared = None
    for pipeline in active:
        rows, samples, _ = v2.pod_stream(profile, pipeline, clock, seeds, -1.0, end + 0.5)
        support = {n: stamp for stamp, n, new in rows if new and start <= stamp <= end}
        shared = set(support) if shared is None else shared.intersection(support)
        if pipeline == current:
            current_rows, current_support, current_samples = rows, support, samples

    sample_ids = sorted(shared)
    if not sample_ids:
        raise ValueError(f"No common fresh holdout samples for {trial_key(archived)}")
    if archived["status"] != "scored":
        raise ValueError("The frozen full v2 grid must contain scored trials")

    def plate(t):
        if t < boundary:
            return v2.calibration_pose(archived["motion"], t)
        return v2.holdout_pose(t)

    def world(t):
        return v2.yaw(archived["true_heading_deg"] + archived["drift_deg_per_min"] * (t - midpoint) / 60)

    mount_rng = random.Random(seeds["mount"])
    axis = [mount_rng.uniform(-1, 1) for _ in range(3)]
    mount = v2.axis_angle(axis, archived["mount_deg"])
    optical_rng = random.Random(seeds["optical"])
    optical = [
        v2.fixture.perturb_pose(plate(i / v2.OPTICAL_HZ), optical_rng, profile.optical_noise_deg)
        for i in range(round((end + 0.5) * v2.OPTICAL_HZ) + 1)
    ]
    errors = v2.fusion_errors(profile, current_samples, seeds["fusion"])
    observations = {}

    def observed(n):
        if n not in observations:
            t = current_samples[n]
            orientation = v2.multiply(v2.multiply(world(t), plate(t)), mount)
            observations[n] = v2.multiply(orientation, v2.exp_deg(errors[n]))
        return observations[n]

    fit = [(s, observed(n)) for s, n, _ in current_rows if v2.FIT_START_S <= s <= end_fit]
    stamps, fit_observations = zip(*fit)
    offset = archived["fitted_offset_ms"]
    fitted_world = v2.yaw(archived["fitted_heading_deg"])
    fit_refs = [v2.multiply(fitted_world, v2.fixture.optical_at(optical, s + offset / 1000)) for s in stamps]
    # v2 saves the offset and heading. Recover its final mount at those exact parameters.
    fitted_mount = v2.fixture.fit_mount(fit_refs, fit_observations)
    calibration = v2.fixture.rms_error(fit_refs, fit_observations, fitted_mount)
    if (len(fit) != archived["fit_rows"]
            or not math.isclose(calibration, archived["calibration_rmse_deg"], abs_tol=1e-7)):
        raise ValueError(f"Could not reproduce v2 fit for {trial_key(archived)}")

    def fitted_score(ids):
        refs = [v2.multiply(fitted_world, v2.fixture.optical_at(optical, current_support[n] + offset / 1000))
                for n in ids]
        return v2.fixture.rms_error(refs, [observed(n) for n in ids], fitted_mount)

    if not math.isclose(fitted_score(current_support), archived["heldout_common_rmse_deg"], abs_tol=1e-7):
        raise ValueError(f"Could not reproduce the v2 holdout for {trial_key(archived)}")

    fitted_rmse = fitted_score(sample_ids)
    ideal_refs = [
        v2.multiply(world(current_samples[n]), v2.fixture.optical_at(optical, current_samples[n]))
        for n in sample_ids
    ]
    oracle_rmse = v2.fixture.rms_error(ideal_refs, [observed(n) for n in sample_ids], mount)
    return {
        "injected_offset_ms": archived["injected_offset_ms"],
        "mount_deg": archived["mount_deg"],
        "seed": seed,
        "common_fresh_samples": len(sample_ids),
        "sample_ids_sha256": sha256(json.dumps(sample_ids, separators=(",", ":")).encode()),
        "fitted_rmse_deg": fitted_rmse,
        "oracle_rmse_deg": oracle_rmse,
        "excess_rmse_deg": fitted_rmse - oracle_rmse,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, choices=range(len(grid.CELLS)), required=True)
    parser.add_argument("--v2-tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = (args.v2_tasks / f"task-{args.task}.json").read_bytes()
    archived = json.loads(raw)
    cell = tuple(archived[key] for key in ("motion", "fit_duration_s", "profile", "pipeline"))
    sources = source_hashes()
    if (archived["task"] != args.task or cell != grid.CELLS[args.task]
            or archived["trial_limit"] is not None
            or archived["source_sha256"] != {key: sources[key] for key in grid.SOURCES}
            or [trial_key(row) for row in archived["trials"]] != list(grid.TRIALS)):
        raise ValueError(f"Unexpected v2 cell or input provenance for task {args.task}")

    result = {
        "schema": 3,
        "task": args.task,
        **dict(zip(("motion", "fit_duration_s", "profile", "pipeline"), cell)),
        "v2_input_sha256": sha256(raw),
        "source_sha256": sources,
        "trials": [score_trial(row) for row in archived["trials"]],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write("\n")
    print(f"Task {args.task}: scored and reproduced {len(result['trials'])} v2 fits")


if __name__ == "__main__":
    main()
