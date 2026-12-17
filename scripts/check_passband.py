"""Measure the contiguous peak passband of each explicitly grouped transfer trace."""
from argparse import ArgumentParser
import csv
import json
import math
from pathlib import Path
import sys

if __package__:
    from . import mwp_csv
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import mwp_csv
    finally:
        sys.path.pop(0)


def measure(points, edge="linear", drop_db=3.0):
    """points: (frequency_GHz, amplitude_dB) pairs. Return brackets and estimates."""
    if not (math.isfinite(drop_db) and drop_db > 0) or edge not in {"midpoint", "linear"}:
        raise ValueError("Need a positive finite drop and an edge mode")
    xy = sorted(points)
    if len(xy) < 3 or not all(math.isfinite(v) for row in xy for v in row):
        raise ValueError("Need at least three finite pairs")
    if any(b[0] <= a[0] for a, b in zip(xy, xy[1:])):
        raise ValueError("Duplicate frequencies: split by channel, configuration and excitation or aggregate replicates explicitly")
    peak = max(range(len(xy)), key=lambda i: xy[i][1])
    level = xy[peak][1] - drop_db
    left = right = peak
    while left and xy[left-1][1] >= level:
        left -= 1
    while right+1 < len(xy) and xy[right+1][1] >= level:
        right += 1
    if not left or right+1 == len(xy):
        raise ValueError("Unbracketed edge: extend the frequency span")
    def crossing(i):
        x, y = xy[i]
        u, v = xy[i+1]
        return x + (u-x) * (0.5 if edge == "midpoint" else (level-y)/(v-y))
    lo, hi = crossing(left-1), crossing(right)
    warnings = []
    if any(y >= level for _, y in xy[:left] + xy[right+1:]):
        warnings.append("Additional passband or hole above threshold")
    if right-left < 2:
        warnings.append("Fewer than three in-band samples")
    return dict(lower_GHz=lo, upper_GHz=hi, center_GHz=(lo+hi)/2, bandwidth_GHz=hi-lo,
                lower_bracket_GHz=[xy[left-1][0], xy[left][0]], upper_bracket_GHz=[xy[right][0], xy[right+1][0]],
                peak_dB=xy[peak][1], threshold_dB=level, in_band_points=right-left+1, warnings=warnings)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    mwp_csv.add_sweep_arguments(parser)
    parser.add_argument("--response", default="magnitude_dB")
    parser.add_argument("--edge", choices=["linear", "midpoint"], default="linear")
    parser.add_argument("--drop-db", type=float, default=3)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    out = []
    try:
        columns, _, _, traces = mwp_csv.read_sweeps(
            args.path, args.frequency, args.frequency_unit, args.group)
        if args.response not in columns:
            raise ValueError(f"Missing column {args.response}")
        for index, (group, rows) in enumerate(traces.items(), start=1):
            mwp_csv.check_conditions(columns, rows, args.group)
            points = [(f, mwp_csv.number(row[args.response], args.response, line))
                      for line, f, row in rows]
            try:
                result = measure(points, args.edge, args.drop_db)
            except ValueError as exc:
                raise ValueError(f"trace {index}: {exc}") from exc
            out.append(dict(group=dict(zip(args.group, group)), **result))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(mwp_csv.diagnostic(exc, args.share))
    report = mwp_csv.share_summary("passband", out) if args.share else out
    print(json.dumps(report, indent=2, allow_nan=False))
    if args.strict and any(r["warnings"] for r in out):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
