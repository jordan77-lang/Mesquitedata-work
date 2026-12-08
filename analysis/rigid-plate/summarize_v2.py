"""Validate every v2 sweep shard and write a compact CSV summary.

Error columns are statistics over trials of a per-trial value (for the RMSE metrics, a trial-level
RMSE): `_trial_median` and `_trial_p95`. With 54 trials per cell the p95 sits near the third-largest
trial; partial (`--limit`) runs say almost nothing about tails.
"""

import argparse
import csv
import json
import statistics
from pathlib import Path

import fixture_v2 as v2
import sweep_v2
from summarize import percentile

ERRORS = tuple(v2.RECOVERY_LIMITS) + (
    "heldout_common_rmse_deg", "oracle_common_rmse_deg", "excess_common_rmse_deg")
PAIRED_REFERENCE = {"flagged": "stock", "decode_stamp": "flagged"}


def load(directory):
    expected = {directory / f"task-{i}.json" for i in range(len(sweep_v2.CELLS))}
    if set(directory.glob("task-*.json")) != expected:
        raise ValueError("Expected one JSON result per Slurm array task")
    hashes = sweep_v2.source_hashes()
    documents = []
    for index, cell in enumerate(sweep_v2.CELLS):
        document = json.loads((directory / f"task-{index}.json").read_text(encoding="utf-8"))
        actual = document["motion"], document["fit_duration_s"], document["profile"], document["pipeline"]
        if document["task"] != index or actual != cell or document["source_sha256"] != hashes:
            raise ValueError(f"Invalid settings or source hashes for task {index}")
        settings = json.loads(json.dumps(v2.PROFILES[cell[2]]._asdict()))
        if (document["profile_settings"] != settings
                or document["recovery_limits"] != v2.RECOVERY_LIMITS
                or document["identifiability_limits"] != v2.IDENTIFIABILITY_LIMITS
                or document["sigma_ref_deg"] != v2.SIGMA_REF_DEG):
            raise ValueError(f"Invalid profile settings or limits for task {index}")
        keys = [(t["injected_offset_ms"], t["mount_deg"], t["seed"]) for t in document["trials"]]
        if keys != list(sweep_v2.TRIALS[:document["trial_limit"]]):
            raise ValueError(f"Incomplete trial grid for task {index}")
        for t in document["trials"]:
            if t["status"] != "scored":
                continue
            accurate = all(t[k] <= v for k, v in v2.RECOVERY_LIMITS.items())
            identifiable = all(t[k] <= v for k, v in v2.IDENTIFIABILITY_LIMITS.items())
            if (accurate, identifiable, accurate and identifiable) != (
                    t["accurate"], t["identifiable"], t["recovered"]):
                raise ValueError(f"Inconsistent flags for task {index}")
        documents.append(document)
    limits = {d["trial_limit"] for d in documents}
    if len(limits) != 1:
        raise ValueError("Tasks were run with different trial limits")
    return documents, limits.pop()


def stat(values, fn):
    values = [v for v in values if v is not None]
    return fn(values) if values else None


def paired(trials, reference_trials, metric):
    reference = {(t["injected_offset_ms"], t["mount_deg"], t["seed"]): t for t in reference_trials}
    deltas = []
    for t in trials:
        r = reference.get((t["injected_offset_ms"], t["mount_deg"], t["seed"]))
        if r and t["status"] == r["status"] == "scored" and t[metric] is not None and r[metric] is not None:
            deltas.append(t[metric] - r[metric])
    return deltas


def summarize(directory):
    documents, limit = load(directory)
    by_cell = {sweep_v2.CELLS[d["task"]]: d for d in documents}
    rows = []
    for document in documents:
        motion, duration, profile, pipeline = cell = sweep_v2.CELLS[document["task"]]
        trials = document["trials"]
        scored = [t for t in trials if t["status"] == "scored"]
        row = {
            "task": document["task"],
            "motion": motion,
            "fit_duration_s": duration,
            "profile": profile,
            "pipeline": pipeline,
            "trials": len(trials),
            "scored": len(scored),
            "accurate_fraction": sum(t["accurate"] for t in trials) / len(trials),
            "identifiable_fraction": sum(t["identifiable"] for t in trials) / len(trials),
            "recovered_fraction": sum(t["recovered"] for t in trials) / len(trials),
        }
        for metric in ERRORS:
            values = [t[metric] for t in scored]
            row[f"{metric}_trial_median"] = stat(values, statistics.median)
            row[f"{metric}_trial_p95"] = stat(values, lambda v: percentile(v, 0.95))
        row["holdout_served_fraction_mean"] = statistics.fmean(t["holdout_served_fraction"] for t in trials)
        row["holdout_new_fraction_mean"] = statistics.fmean(t["holdout_new_fraction"] for t in trials)
        row["fit_stale_fraction_mean"] = statistics.fmean(t["fit_stale_fraction"] for t in trials)
        row["sample_age_mean_ms"] = stat([t["sample_age_mean_ms"] for t in scored], statistics.fmean)
        row["sample_age_p95_ms_trial_median"] = stat([t["sample_age_p95_ms"] for t in scored], statistics.median)
        row["sd_offset_ms_trial_median"] = stat([t["sd_offset_ms"] for t in scored], statistics.median)
        row["sd_heading_deg_trial_median"] = stat([t["sd_heading_deg"] for t in scored], statistics.median)

        reference = PAIRED_REFERENCE.get(pipeline)
        ref_doc = by_cell.get((motion, duration, profile, reference)) if reference else None
        row["paired_reference"] = reference if ref_doc else ""
        common = paired(trials, ref_doc["trials"], "heldout_common_rmse_deg") if ref_doc else []
        offsets = paired(trials, ref_doc["trials"], "offset_abs_error_ms") if ref_doc else []
        excess = paired(trials, ref_doc["trials"], "excess_common_rmse_deg") if ref_doc else []
        row["paired_trials"] = len(common)
        row["paired_delta_heldout_common_rmse_deg_median"] = stat(common, statistics.median)
        row["paired_delta_excess_common_rmse_deg_median"] = stat(excess, statistics.median)
        row["paired_delta_offset_abs_error_ms_median"] = stat(offsets, statistics.median)
        rows.append(row)
    return rows, limit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows, limit = summarize(args.results)
    with args.output.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    scope = "full grid" if limit is None else f"PARTIAL grid, first {limit} trial(s) per cell"
    print(f"Verified {len(rows)} tasks and {sum(r['trials'] for r in rows)} trials ({scope}).")


if __name__ == "__main__":
    main()
