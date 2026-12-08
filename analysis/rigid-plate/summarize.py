"""Validate every sweep shard and write a compact CSV summary."""

import argparse
import csv
import json
import math
import statistics
from pathlib import Path

import sweep


def percentile(values, fraction):
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lo = math.floor(position)
    hi = math.ceil(position)
    return ordered[lo] + (position - lo) * (ordered[hi] - ordered[lo])


def summarize(directory):
    expected = {directory / f"task-{i}.json" for i in range(len(sweep.CELLS))}
    if set(directory.glob("task-*.json")) != expected:
        raise ValueError("Expected one JSON result per Slurm array task")
    hashes = sweep.source_hashes()
    rows = []
    for index, cell in enumerate(sweep.CELLS):
        document = json.loads((directory / f"task-{index}.json").read_text(encoding="utf-8"))
        actual = document["motion"], document["fit_duration_s"], document["profile"]
        if document["task"] != index or actual != cell or document["source_sha256"] != hashes:
            raise ValueError(f"Invalid settings or source hashes for task {index}")
        if document["profile_settings"] != sweep.PROFILES[cell[2]]._asdict():
            raise ValueError(f"Invalid profile settings for task {index}")
        trials = document["trials"]
        keys = [(row["offset_ms"], row["mount_deg"], row["seed"]) for row in trials]
        if keys != list(sweep.TRIALS) or document["recovery_limits"] != sweep.RECOVERY_LIMITS:
            raise ValueError(f"Incomplete trial grid or invalid recovery limits for task {index}")
        scored = [row for row in trials if row["status"] == "scored"]
        recovered = sum(all(row[k] <= v for k, v in sweep.RECOVERY_LIMITS.items()) for row in scored)
        if recovered != sum(row["recovered"] for row in trials):
            raise ValueError(f"Inconsistent recovery flags for task {index}")
        row = {
            "task": index,
            "motion": cell[0],
            "fit_duration_s": cell[1],
            "profile": cell[2],
            "trials": len(trials),
            "scored": len(scored),
            "recovered": recovered,
            "recovery_fraction": recovered / len(trials),
            "holdout_coverage_p05": percentile([x["holdout_coverage"] for x in trials], 0.05),
            "near_min_offset_span_median_ms": statistics.median(
                x["near_min_offset_span_ms"] for x in scored) if scored else None,
        }
        for metric in sweep.RECOVERY_LIMITS:
            row[f"{metric}_p95"] = percentile([x[metric] for x in scored], 0.95)
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = summarize(args.results)
    with args.output.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified {len(rows)} tasks and {sum(row['trials'] for row in rows)} trials.")


if __name__ == "__main__":
    main()
