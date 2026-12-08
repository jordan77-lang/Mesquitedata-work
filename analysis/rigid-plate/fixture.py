"""Synthetic rigid-plate clock and mounting recovery with an optical reference."""

import argparse
import hashlib
import json
import math
import random
from pathlib import Path


OPTICAL_HZ = 120
POD_HZ = 32
DURATION_S = 12
SEARCH_LIMIT_MS = 100
AMBIGUITY_RMSE_DEG = 0.01
MOTIONS = ("steady", "reversals", "multiaxis")
X_AXIS = (1, 0, 0)
Y_AXIS = (0, 1, 0)
Z_AXIS = (0, 0, 1)


def multiply(a, b):
    """Compose active rotations in scalar-first quaternion order."""
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (
        aw*bw - ax*bx - ay*by - az*bz,
        aw*bx + ax*bw + ay*bz - az*by,
        aw*by - ax*bz + ay*bw + az*bx,
        aw*bz + ax*by - ay*bx + az*bw,
    )


def inverse(q):
    return q[0], -q[1], -q[2], -q[3]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def normalize(q):
    length = math.sqrt(dot(q, q))
    return tuple(value / length for value in q)


def axis_angle(axis, angle_deg):
    unit_axis = normalize(axis)
    half_angle = math.radians(angle_deg) / 2
    return (math.cos(half_angle), *(math.sin(half_angle) * v for v in unit_axis))


def angle_deg(a, b):
    relative = multiply(inverse(a), b)
    return math.degrees(2 * math.atan2(math.hypot(*relative[1:]), abs(relative[0])))


def slerp(a, b, fraction):
    cosine = dot(a, b)
    if cosine < 0:
        b = tuple(-value for value in b)
        cosine = -cosine
    if cosine > 0.999999:
        return normalize(tuple(x + fraction * (y - x) for x, y in zip(a, b)))
    angle = math.acos(cosine)
    left = math.sin((1 - fraction) * angle) / math.sin(angle)
    right = math.sin(fraction * angle) / math.sin(angle)
    return tuple(left * x + right * y for x, y in zip(a, b))


def plate_pose(motion, time_s):
    if motion == "steady":
        return axis_angle(Z_AXIS, 100 * time_s)
    if motion == "reversals":
        return axis_angle(Z_AXIS, 65 * math.sin(1.7 * time_s) + 18 * math.sin(3.1 * time_s))
    if motion == "multiaxis":
        yaw = axis_angle(Z_AXIS, 55 * math.sin(1.3 * time_s))
        pitch = axis_angle(Y_AXIS, 40 * math.sin(2.1 * time_s))
        roll = axis_angle(X_AXIS, 35 * math.sin(2.9 * time_s))
        return multiply(multiply(yaw, pitch), roll)
    raise ValueError(f"Unknown motion: {motion}")


def perturb_pose(q, rng, noise_deg):
    if noise_deg == 0:
        return q
    rotation_vector = tuple(rng.gauss(0, noise_deg) for _ in range(3))
    angle = math.hypot(*rotation_vector)
    return multiply(q, axis_angle(rotation_vector, angle))


def optical_at(optical, time_s):
    index = time_s * OPTICAL_HZ
    if not 0 <= index <= len(optical) - 1:
        raise ValueError(f"Time {time_s} lies outside the optical recording")
    frame = int(index)
    if frame == len(optical) - 1:
        return optical[frame]
    return slerp(optical[frame], optical[frame + 1], index - frame)


def rms_error(references, measured, mount):
    squared_errors = (
        angle_deg(multiply(reference, mount), observation)**2
        for reference, observation in zip(references, measured)
    )
    return math.sqrt(sum(squared_errors) / len(references))


def fit_mount(references, measured):
    rotations = [
        multiply(inverse(reference), observation)
        for reference, observation in zip(references, measured)
    ]
    # The mounting rotations are clustered in this pilot. Average them in the same quaternion hemisphere.
    anchor = rotations[0]
    aligned = [q if dot(anchor, q) >= 0 else tuple(-value for value in q) for q in rotations]
    return normalize(tuple(sum(component) for component in zip(*aligned)))


def fit_offset_and_mount(optical, samples):
    times, measured = zip(*samples)

    def evaluate(offset_ms):
        references = [optical_at(optical, t + offset_ms / 1000) for t in times]
        mount = fit_mount(references, measured)
        return rms_error(references, measured, mount), offset_ms, mount

    coarse = [evaluate(offset) for offset in range(-SEARCH_LIMIT_MS, SEARCH_LIMIT_MS + 1, 5)]
    best = min(coarse)
    for radius_ms, step_ms in ((5, 1), (1, 0.1)):
        center = best[1]
        count = round(radius_ms / step_ms)
        offsets = [round(center + i * step_ms, 4) for i in range(-count, count + 1)]
        results = [evaluate(offset) for offset in offsets if abs(offset) <= SEARCH_LIMIT_MS]
        best = min(results)

    resid, offset_ms, mount = best
    close = [candidate_ms for error, candidate_ms, _ in coarse if error <= resid + AMBIGUITY_RMSE_DEG]
    nearby_span_ms = max(close) - min(close) if close else 0
    return resid, offset_ms, mount, nearby_span_ms


def run_case(motion, offset_ms, mount_deg, seed, noise_deg):
    """The synthetic optical and pod worlds are registered before fitting the mount."""
    mount = axis_angle((1, 2, -1), mount_deg)
    optical_rng = random.Random(seed)
    pod_rng = random.Random(seed + 10000)
    optical = [
        perturb_pose(plate_pose(motion, i / OPTICAL_HZ), optical_rng, noise_deg)
        for i in range(DURATION_S * OPTICAL_HZ + 1)
    ]

    samples = []
    for index in range(POD_HZ // 4, (DURATION_S * POD_HZ) - POD_HZ // 4):
        pod_time = index / POD_HZ
        pose = plate_pose(motion, pod_time + offset_ms / 1000)
        observed = perturb_pose(multiply(pose, mount), pod_rng, noise_deg)
        samples.append((pod_time, observed))

    fit = [(t, q) for t, q in samples if t <= 0.55 * DURATION_S]
    holdout = [(t, q) for t, q in samples if t >= 0.65 * DURATION_S]
    rms, fitted_offset, fitted_mount, nearby_span = fit_offset_and_mount(optical, fit)
    held_times, held_quats = zip(*holdout)
    references = [optical_at(optical, t + fitted_offset / 1000) for t in held_times]

    return {
        "motion": motion,
        "seed": seed,
        "noise_deg_per_axis": noise_deg,
        "optical_hz": OPTICAL_HZ,
        "pod_hz": POD_HZ,
        "true_offset_ms": offset_ms,
        "fitted_offset_ms": fitted_offset,
        "offset_abs_error_ms": abs(fitted_offset - offset_ms),
        "true_mount_deg": mount_deg,
        "mount_geodesic_error_deg": round(angle_deg(mount, fitted_mount), 6),
        "calibration_rmse_deg": round(rms, 6),
        "heldout_rmse_deg": round(rms_error(references, held_quats, fitted_mount), 6),
        "coarse_near_min_offset_span_ms": nearby_span,
        "near_min_rmse_tolerance_deg": AMBIGUITY_RMSE_DEG,
        "fit_samples": len(fit),
        "heldout_samples": len(holdout),
    }


def smoke():
    results = [run_case(motion, 37, 14, seed=1, noise_deg=0) for motion in MOTIONS]
    if results[0]["coarse_near_min_offset_span_ms"] < 190:
        raise RuntimeError("The steady-turn control did not expose the expected ambiguity")
    for row in results[1:]:
        if row["offset_abs_error_ms"] > 0.1 or row["mount_geodesic_error_deg"] > 0.01:
            raise RuntimeError(f"Failed recovery for {row['motion']}: {row}")
        if row["heldout_rmse_deg"] > 0.01:
            raise RuntimeError(f"Failed held-out orientation check for {row['motion']}: {row}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, choices=range(12))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if args.task is None:
        results = smoke()
    else:
        condition, motion_index = divmod(args.task, len(MOTIONS))
        offset_ms, mount_deg = ((37, 14), (37, 0), (0, 14), (0, 0))[condition]
        results = [run_case(MOTIONS[motion_index], offset_ms, mount_deg, seed=1, noise_deg=0.015)]
    output = json.dumps({
        "task": args.task,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "results": results,
    }, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(output)
    print(output, end="")


if __name__ == "__main__":
    main()
