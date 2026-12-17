#!/usr/bin/env python3
"""Audit analog RF power data or detector readouts from microwave photonic links."""
import argparse
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
from statistics import fmean
import sys

if __package__:
    from . import mwp_csv
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import mwp_csv
    finally:
        sys.path.pop(0)


ALIASES = {
    "I": ("I_V", "I_dc_V"),
    "Q": ("Q_V", "Q_dc_V"),
    "VPHS": ("VPHS_V", "vphs_v", "VPHS", "vphs"),
    "VMAG": ("VMAG_V", "vmag_v", "VMAG", "vmag"),
    "amplitude": ("pd_rf_rms_V", "rf_meas_rms_V", "amplitude_rms_V"),
}
ANALOG = ("input_power_dBm", "output_power_dBm", "gain_dB", "noise_floor_dBm", "spur_dBc")


def trend(values, label, warnings):
    """Separate weak monotonicity from a strictly ordered sampled response."""
    if len(values) < 2:
        return {"monotonic": None, "strictly_monotonic": None}
    diffs = [b - a for a, b in zip(values, values[1:])]
    eps = 1e-10
    monotone = min(diffs) >= -eps or max(diffs) <= eps
    strict = min(diffs) > eps or max(diffs) < -eps
    if not monotone:
        warnings.append(f"{label} is not monotonic; frequency inversion may be ambiguous.")
    if any(abs(d) <= eps for d in diffs):
        warnings.append(f"{label} has a plateau; multiple frequencies share a readout.")
    return {"monotonic": monotone, "strictly_monotonic": strict}


def iq_summary(bins, warnings):
    """Equal-weight circular average within a frequency, then unwrap in GHz order."""
    phases = []
    invalid = []
    for freq in sorted(bins):
        pairs = [(r["I"], r["Q"]) for r in bins[freq]]
        if any(i == 0 and q == 0 for i, q in pairs):
            invalid.append(freq)
            continue
        angles = [math.atan2(q, i) for i, q in pairs]
        x = fmean(math.cos(a) for a in angles)
        y = fmean(math.sin(a) for a in angles)
        if math.hypot(x, y) < 1e-12:
            invalid.append(freq)
            continue
        phases.append(math.atan2(y, x))

    result = dict(points=len(phases), invalid_frequencies_GHz=invalid, phase_span_deg=None,
                  monotonic=None, strictly_monotonic=None)
    if invalid:
        warnings.append("Undefined I/Q phase from a zero vector or cancelling replicates. "
                        "No unwrapping across missing samples.")
        return result
    unwrapped = phases[:1]
    for prev, current in zip(phases, phases[1:]):
        delta = math.remainder(current - prev, math.tau)
        if math.isclose(abs(delta), math.pi, abs_tol=1e-12, rel_tol=0):
            warnings.append("I/Q phase step of 180 degrees has ambiguous sign. Refine the sweep.")
            return result
        unwrapped.append(unwrapped[-1] + delta)
    result["phase_span_deg"] = math.degrees(max(unwrapped) - min(unwrapped))
    result.update(trend(unwrapped, "I/Q phase", warnings))
    return result


def detector_summary(rows, fields, warnings):
    if bool(fields["I"]) != bool(fields["Q"]):
        raise ValueError("I/Q phase requires both I and Q columns")
    if not any(fields.values()):
        raise ValueError("No detector columns. Expected I/Q, VPHS, VMAG or RMS amplitude.")
    bins = defaultdict(list)
    for line, f, raw in rows:
        bins[f].append({k: mwp_csv.number(raw[c], c, line) for k, c in fields.items() if c})
    freqs = sorted(bins)
    if len(freqs) < 3:
        warnings.append("Fewer than 3 distinct frequencies; sweep checks are weak.")
    else:
        steps = [b - a for a, b in zip(freqs, freqs[1:])]
        if max(steps) > 2.5 * min(steps):
            warnings.append("Irregular frequency grid. Review interpolation and phase step size.")

    result = {}
    if fields["I"]:
        result["iq_phase"] = iq_summary(bins, warnings)
    for key in ("VPHS", "VMAG"):
        if not fields[key]:
            continue
        readings = [r[key] for batch in bins.values() for r in batch]
        clipped = sum(v <= 0.03 or v >= 1.77 for v in readings)
        section = dict(points=len(freqs), min_V=min(readings), max_V=max(readings),
                       near_clip_points=clipped)
        if key == "VPHS":
            means = [fmean(r[key] for r in bins[f]) for f in freqs]
            section.update(trend(means, "AD8302 VPHS", warnings))
        if clipped:
            warnings.append(f"AD8302 {key} has raw readings near the nominal output limits.")
        result["ad8302_" + key.lower()] = section
    if fields["amplitude"]:
        rms = [r["amplitude"] for batch in bins.values() for r in batch]
        result["amplitude"] = dict(min_V=min(rms), max_V=max(rms))
        if min(rms) < 0:
            warnings.append("Negative RMS amplitude.")
    return result


def analog_summary(rows, columns, warnings):
    """Per-row electrical power checks. Do not pool powers by frequency."""
    keys = [c for c in ANALOG if c in columns]
    if "gain_dB" not in keys and "output_power_dBm" not in keys:
        raise ValueError("Analog mode needs gain_dB or output_power_dBm")
    gains = []
    mismatch = []
    for line, _, raw in rows:
        r = {c: mwp_csv.number(raw[c], c, line) for c in keys}
        if "input_power_dBm" in r and "output_power_dBm" in r:
            gain = r["output_power_dBm"] - r["input_power_dBm"]
            # Allow for binary rounding at the inclusive 0.05 dB boundary.
            if "gain_dB" in r and abs(r["gain_dB"] - gain) > 0.05 + 1e-12:
                mismatch.append(line)
            gains.append(gain)
        elif "gain_dB" in r:
            gains.append(r["gain_dB"])
    if mismatch:
        warnings.append("Gain differs from output minus input by more than 0.05 dB.")
    return {"analog": dict(gain_min_dB=min(gains) if gains else None,
                           gain_max_dB=max(gains) if gains else None,
                           gain_mismatch_rows=mismatch)}


def audit(path, *, mode="auto", group=(), frequency=None, frequency_unit=None,
          share=False, include_path=False):
    path = Path(path)
    if share and include_path:
        raise ValueError("--share and --include-path are mutually exclusive")
    columns, freq, unit, traces = mwp_csv.read_sweeps(
        path, frequency, frequency_unit, group, allow_power_only=mode != "detector")
    fields = {k: next((c for c in aliases if c in columns), None) for k, aliases in ALIASES.items()}
    if mode == "auto":
        if any(fields[k] for k in ("I", "Q", "VPHS", "VMAG")):
            mode = "detector"
        elif "gain_dB" in columns or "output_power_dBm" in columns:
            mode = "analog"
        else:
            mode = "detector"

    if mode == "detector" and freq is None:
        raise ValueError("Detector mode requires a --frequency column")
    reports = []
    for key, rows in traces.items():
        freqs = {f for _, f, _ in rows if f is not None}
        warnings = []
        if mode == "detector":
            mwp_csv.check_conditions(columns, rows, group)
            result = detector_summary(rows, fields, warnings)
        else:
            result = analog_summary(rows, columns, warnings)
        reports.append(dict(group=dict(zip(group, key)), rows=len(rows), frequency_points=len(freqs),
                            frequency_min_GHz=min(freqs, default=None),
                            frequency_max_GHz=max(freqs, default=None),
                            warnings=warnings, **result))

    if share:
        return mwp_csv.share_summary(mode, reports)
    summary = dict(path=str(path.resolve()) if include_path else path.name,
                   mode=mode, columns=columns, frequency_unit=unit,
                   recognized_columns={"frequency": freq, **fields})
    if not group:
        summary.update(reports[0])
    else:
        issues = [f"{r['group']}: {w}" for r in reports for w in r["warnings"]]
        summary.update(group_by=list(group), groups=reports, warnings=issues,
                       rows=sum(r["rows"] for r in reports))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    mwp_csv.add_sweep_arguments(parser, path_option=True)
    parser.add_argument("--mode", choices=("auto", "analog", "detector"), default="auto")
    parser.add_argument("--output", type=Path, help="Optional JSON output path")
    parser.add_argument("--strict", action="store_true", help="Exit nonzero on warnings")
    args = parser.parse_args()
    try:
        summary = audit(args.csv_path, mode=args.mode, group=args.group,
                        frequency=args.frequency, frequency_unit=args.frequency_unit,
                        share=args.share, include_path=args.include_path)
        payload = json.dumps(summary, indent=2, allow_nan=False)
        if args.output:
            if args.output.resolve() == args.csv_path.resolve() or (
                    args.output.exists() and args.output.samefile(args.csv_path)):
                raise ValueError("Choose a JSON path separate from the input CSV")
            args.output.write_text(payload + "\n", encoding="utf-8")
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(mwp_csv.diagnostic(exc, args.share))
    print(payload)
    if args.strict and any(g["warnings"] for g in summary.get("groups", [summary])):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
