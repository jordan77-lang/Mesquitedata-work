"""Audit v2 pipeline comparisons on the exact intersection of held-out pod sample IDs."""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import sys
import tarfile
import tempfile


def bounds(duration):
    end_fit = v2.FIT_START_S + duration
    start = end_fit + v2.HOLDOUT_GAP_S
    return end_fit, start, start + v2.HOLDOUT_DURATION_S


def timing(row, pipelines):
    duration = row["fit_duration_s"]
    end_fit, start, end = bounds(duration)
    midpoint = v2.FIT_START_S + duration / 2
    settings = v2.PROFILES[row["profile"]]
    clock = v2.Clock(row["injected_offset_ms"] / 1000, row["clock_rate_ppm"], midpoint)
    streams = "mount", "chip", "decode", "stall", "radio", "fusion", "optical"
    seeds = {name: row["seed"] + 10000 * k for k, name in enumerate(streams, start=1)}
    full = {}
    supports = {}
    for pipeline in pipelines:
        rows, samples, _ = v2.pod_stream(settings, pipeline, clock, seeds, -1.0, end + 0.5)
        full[pipeline] = rows
        supports[pipeline] = {n: stamp for stamp, n, fresh in rows if fresh and start <= stamp <= end}
    return (end_fit, start, end, midpoint, settings, seeds, samples, full, supports)


def recheck_exact_intersection(rows, stream):
    end_fit, _, end, midpoint, settings, seeds, samples, full, supports = stream
    paired_ids = sorted(supports["flagged"].keys() & supports["decode_stamp"].keys())
    if not paired_ids:
        return None
    row = rows["flagged"]
    boundary = end_fit + v2.HOLDOUT_GAP_S / 2

    def plate(t):
        return v2.calibration_pose(row["motion"], t) if t < boundary else v2.holdout_pose(t)

    rng = random.Random(seeds["mount"])
    original_axis = [rng.uniform(-1, 1) for _ in range(3)]
    mount = v2.axis_angle(original_axis, row["mount_deg"])
    optical_rng = random.Random(seeds["optical"])
    optical = [v2.fixture.perturb_pose(plate(i / v2.OPTICAL_HZ), optical_rng, settings.optical_noise_deg)
               for i in range(round((end + 0.5) * v2.OPTICAL_HZ) + 1)]
    errors = v2.fusion_errors(settings, samples, seeds["fusion"])
    observed = {}

    def orientation(n):
        if n not in observed:
            t = samples[n]
            heading = row["true_heading_deg"] + row["drift_deg_per_min"] * (t - midpoint) / 60
            observed[n] = v2.multiply(v2.multiply(v2.multiply(v2.yaw(heading), plate(t)), mount),
                                      v2.exp_deg(errors[n]))
        return observed[n]

    rescore = {}
    for pipeline in ("flagged", "decode_stamp"):
        archived = rows[pipeline]
        fit_data = [(stamp, orientation(n)) for stamp, n, _ in full[pipeline]
                    if v2.FIT_START_S <= stamp <= end_fit]
        assert len(fit_data) == archived["fit_rows"]
        fit_rmse, offset_ms, heading, mount_fit = v2.fit_given_offset(optical, fit_data, archived["fitted_offset_ms"])
        assert math.isclose(fit_rmse, archived["calibration_rmse_deg"], abs_tol=1e-7)
        assert abs(v2.wrap_deg(heading - archived["fitted_heading_deg"])) < 1e-6
        support = supports[pipeline]

        def score(ids):
            refs = [v2.multiply(v2.yaw(heading), v2.fixture.optical_at(optical, support[n] + offset_ms / 1000))
                    for n in ids]
            return v2.fixture.rms_error(refs, [orientation(n) for n in ids], mount_fit)

        assert math.isclose(score(support), archived["heldout_common_rmse_deg"], abs_tol=1e-7)
        rescore[pipeline] = score(paired_ids)
    return rescore["decode_stamp"] - rescore["flagged"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_folder", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp)
        with tarfile.open(args.run_folder / "submitted.tar.gz", "r:gz") as archive:
            for item in archive.getmembers():
                assert item.isfile()
                (source / Path(item.name).name).write_bytes(archive.extractfile(item).read())
        sys.path.insert(0, str(source))
        global v2
        import fixture_v2 as v2
        hashes = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in source.iterdir() if f.is_file()}
        trials = defaultdict(dict)
        for path in (args.run_folder / "tasks").glob("task-*.json"):
            doc = json.loads(path.read_bytes())
            assert doc["source_sha256"] == hashes
            if doc["profile"] == "ideal":
                continue
            for row in doc["trials"]:
                key = tuple(row[key] for key in (
                    "motion", "fit_duration_s", "profile", "injected_offset_ms", "mount_deg", "seed",
                ))
                trials[key][row["pipeline"]] = row
        assert len(trials) == 1296
        groups = defaultdict(list)
        cached = {}
        for key, pipelines in trials.items():
            assert set(pipelines) == set(v2.PIPELINES)
            if any(row["status"] != "scored" for row in pipelines.values()):
                continue
            timing_key = key[1:4] + (key[-1],)
            if timing_key not in cached:
                cached[timing_key] = timing(pipelines["flagged"], v2.PIPELINES)
            stream = cached[timing_key]
            supports = stream[-1]
            assert supports["stock"].keys() == supports["flagged"].keys()
            delta_drop = (pipelines["flagged"]["heldout_common_rmse_deg"]
                          - pipelines["stock"]["heldout_common_rmse_deg"])
            original = (pipelines["decode_stamp"]["heldout_common_rmse_deg"]
                        - pipelines["flagged"]["heldout_common_rmse_deg"])
            mismatch = len(supports["flagged"].keys() ^ supports["decode_stamp"].keys())
            exact = original if not mismatch else recheck_exact_intersection(pipelines, stream)
            assert exact is not None
            groups[key[:3]].append((delta_drop, original, exact, mismatch))

        with args.output.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["motion", "fit_duration_s", "profile", "matched_trials",
                             "flagged_minus_stock_rmse_median_deg",
                             "decode_minus_flagged_reported_rmse_median_deg",
                             "decode_minus_flagged_exact_rmse_median_deg",
                             "decode_trials_with_edge_difference", "decode_max_edge_sample_difference"])
            for cell, scores in sorted(groups.items()):
                hold_delta, decode_delta, exact_delta, mismatch = zip(*scores)
                writer.writerow([*cell, len(scores), statistics.median(hold_delta), statistics.median(decode_delta),
                                 statistics.median(exact_delta), sum(x > 0 for x in mismatch), max(mismatch)])
        print(f"Validated exact holdout support across {len(groups)} cells.")


if __name__ == "__main__":
    main()
