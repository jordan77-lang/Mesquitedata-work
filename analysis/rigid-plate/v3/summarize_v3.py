"""Validate the v3 grid and summarize paired excess RMSE over trials."""

import argparse
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
import statistics

import fixture_v2 as v2
import oracle_v3 as v3
from summarize import percentile
import sweep_v2 as grid


METRICS = ("fitted_rmse_deg", "oracle_rmse_deg", "excess_rmse_deg")


def summarize(directory, v2_tasks):
    expected = {directory / f"task-{i}.json" for i in range(len(grid.CELLS))}
    if set(directory.glob("task-*.json")) != expected:
        raise ValueError("Expected exactly one v3 result file per task")
    rows = []
    shared = defaultdict(dict)
    sources = v3.source_hashes()
    for i, cell in enumerate(grid.CELLS):
        doc = json.loads((directory / f"task-{i}.json").read_bytes())
        trials = doc["trials"]
        v2_parent = (v2_tasks / f"task-{i}.json").read_bytes()
        if (doc["schema"] != 3 or doc["task"] != i
                or tuple(doc[key] for key in ("motion", "fit_duration_s", "profile", "pipeline")) != cell
                or doc["source_sha256"] != sources or doc["v2_input_sha256"] != v3.sha256(v2_parent)
                or [v3.trial_key(trial) for trial in trials] != list(grid.TRIALS)):
            raise ValueError(f"Invalid v3 provenance or trial assignments in task {i}")
        for trial in trials:
            fitted, oracle, excess = (trial[key] for key in METRICS)
            if (trial["common_fresh_samples"] < 1 or min(fitted, oracle) < 0
                    or not math.isclose(excess, fitted - oracle, abs_tol=1e-12)):
                raise ValueError(f"Invalid paired trial in task {i}")
            group = shared[cell[:3] + v3.trial_key(trial)]
            group[cell[-1]] = (trial["sample_ids_sha256"], trial["common_fresh_samples"], oracle)
        row = {
            "task": i, **dict(zip(("motion", "fit_duration_s", "profile", "pipeline"), cell)),
            "trials": len(trials),
            "common_fresh_samples_min": min(trial["common_fresh_samples"] for trial in trials),
            "negative_excess_trials": sum(trial["excess_rmse_deg"] < 0 for trial in trials),
        }
        for name in METRICS:
            values = [trial[name] for trial in trials]
            row[f"{name}_trial_median"] = statistics.median(values)
            row[f"{name}_trial_p95"] = percentile(values, 0.95)
        rows.append(row)

    for key, by_pipeline in shared.items():
        required = {"stock"} if key[2] == "ideal" else set(v2.PIPELINES)
        if set(by_pipeline) != required or len(set(by_pipeline.values())) != 1:
            raise ValueError(f"Oracle or sample IDs differ between pipelines for {key}")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--v2-tasks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = summarize(args.results, args.v2_tasks)
    with args.output.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified {len(rows)} v3 cells and {sum(r['trials'] for r in rows)} matched trials.")


if __name__ == "__main__":
    main()
