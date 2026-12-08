"""Run one cell of the v2 rigid-plate sweep (unknown heading, sample age, holds, drift)."""

import argparse
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

import fixture_v2 as v2

DURATIONS_S = (6, 12, 24)
OFFSETS_MS = (-73.3, 12.7, 81.1)
MOUNT_ANGLES_DEG = (0, 10, 20)
SEEDS = (101, 102, 103, 104, 105, 106)
CELLS = tuple(
    cell
    for motion in v2.MOTIONS
    for duration in DURATIONS_S
    for cell in [(motion, duration, "ideal", "stock")] + [
        (motion, duration, profile, pipeline)
        for profile in ("moderate", "stress")
        for pipeline in v2.PIPELINES
    ]
)
TRIALS = tuple(itertools.product(OFFSETS_MS, MOUNT_ANGLES_DEG, SEEDS))
SOURCES = ("fixture.py", "sweep.py", "summarize.py", "fixture_v2.py", "sweep_v2.py", "summarize_v2.py",
           "sweep_v2.sbatch")


def source_hashes():
    here = Path(__file__).resolve()
    return {name: hashlib.sha256(here.with_name(name).read_bytes()).hexdigest() for name in SOURCES}


def heading_for(seed):
    return round(random.Random(seed + 70000).uniform(-180, 180), 3)


def cell_document(index, trial_limit=None):
    motion, duration, profile, pipeline = CELLS[index]
    trials = [
        v2.run_trial(motion, duration, profile, pipeline, offset, mount, heading_for(seed), seed)
        for offset, mount, seed in TRIALS[:trial_limit]
    ]
    return {
        "schema": 2,
        "task": index,
        "motion": motion,
        "fit_duration_s": duration,
        "profile": profile,
        "pipeline": pipeline,
        "profile_settings": v2.PROFILES[profile]._asdict(),
        "recovery_limits": v2.RECOVERY_LIMITS,
        "identifiability_limits": v2.IDENTIFIABILITY_LIMITS,
        "sigma_ref_deg": v2.SIGMA_REF_DEG,
        "trial_limit": trial_limit,
        "source_sha256": source_hashes(),
        "python_version": sys.version.split()[0],
        "trials": trials,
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
