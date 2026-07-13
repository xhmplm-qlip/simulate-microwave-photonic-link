#!/usr/bin/env python3
"""Quickly audit a microwave photonic link CSV export."""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


FREQ_ALIASES = ("frequency_GHz", "rf_frequency_GHz", "frequency_true_GHz", "RF_GHz")
I_ALIASES = ("I_V", "I_dc_V")
Q_ALIASES = ("Q_V", "Q_dc_V")
VPHS_ALIASES = ("VPHS_V", "vphs_v", "VPHS", "vphs")
VMAG_ALIASES = ("VMAG_V", "vmag_v", "VMAG", "vmag")
AMP_ALIASES = ("pd_rf_rms_V", "rf_meas_rms_V", "amplitude_rms_V")


def first_present(names, columns):
    for name in names:
        if name in columns:
            return name
    return None


def to_float(value, column, row_number):
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "row {0}: column {1!r} is not numeric: {2!r}".format(row_number, column, value)
        ) from exc


def unwrap(phases):
    if not phases:
        return []
    out = [phases[0]]
    offset = 0.0
    previous = phases[0]
    for phase in phases[1:]:
        delta = phase - previous
        if delta > math.pi:
            offset -= 2.0 * math.pi
        elif delta < -math.pi:
            offset += 2.0 * math.pi
        out.append(phase + offset)
        previous = phase
    return out


def monotonic(values, eps=1e-10):
    diffs = [b - a for a, b in zip(values, values[1:]) if abs(b - a) > eps]
    if not diffs:
        return None
    sign = 1 if sum(diffs) >= 0 else -1
    return all((diff > 0) == (sign > 0) for diff in diffs)


def mean(values):
    return sum(values) / len(values)


def summarize_by_frequency(rows, key, freq_key):
    grouped = defaultdict(list)
    for row in rows:
        if key in row and math.isfinite(row[key]):
            grouped[row[freq_key]].append(row[key])
    freqs = sorted(grouped)
    return freqs, [mean(grouped[freq]) for freq in freqs]


def audit(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames or [])
        if not columns:
            raise ValueError("{0} has no header".format(path))

        freq_col = first_present(FREQ_ALIASES, columns)
        i_col = first_present(I_ALIASES, columns)
        q_col = first_present(Q_ALIASES, columns)
        vphs_col = first_present(VPHS_ALIASES, columns)
        vmag_col = first_present(VMAG_ALIASES, columns)
        amp_col = first_present(AMP_ALIASES, columns)
        if freq_col is None:
            raise ValueError("{0} is missing a frequency column; tried {1}".format(path, FREQ_ALIASES))

        rows = []
        for row_number, raw in enumerate(reader, start=2):
            item = {"frequency": to_float(raw[freq_col], freq_col, row_number)}
            for source, target in (
                (i_col, "I"),
                (q_col, "Q"),
                (vphs_col, "VPHS"),
                (vmag_col, "VMAG"),
                (amp_col, "amplitude"),
            ):
                if source is not None and raw.get(source, "") != "":
                    item[target] = to_float(raw[source], source, row_number)
            rows.append(item)

    warnings = []
    if len(rows) < 3:
        warnings.append("Fewer than 3 rows; phase monotonicity and fit checks are weak.")

    frequencies = sorted({row["frequency"] for row in rows})
    summary = {
        "path": str(path),
        "rows": len(rows),
        "columns": columns,
        "recognized_columns": {
            "frequency": freq_col,
            "I": i_col,
            "Q": q_col,
            "VPHS": vphs_col,
            "VMAG": vmag_col,
            "amplitude": amp_col,
        },
        "frequency_points": len(frequencies),
        "frequency_min_GHz": min(frequencies) if frequencies else None,
        "frequency_max_GHz": max(frequencies) if frequencies else None,
        "warnings": warnings,
    }

    if len(frequencies) >= 3:
        steps = [b - a for a, b in zip(frequencies, frequencies[1:])]
        positive_steps = [step for step in steps if step > 0]
        if positive_steps and max(positive_steps) > 2.5 * min(positive_steps):
            warnings.append("Frequency grid is irregular; interpolation assumptions may need review.")

    if i_col and q_col:
        phase_rows = []
        for row in rows:
            if "I" in row and "Q" in row:
                phase_rows.append({"frequency": row["frequency"], "phase": math.atan2(row["Q"], row["I"])})
        grouped = defaultdict(list)
        for row in phase_rows:
            grouped[row["frequency"]].append(row["phase"])
        freqs = sorted(grouped)
        wrapped = [mean(grouped[freq]) for freq in freqs]
        unwrapped = unwrap(wrapped)
        mono = monotonic(unwrapped)
        summary["iq_phase"] = {
            "points": len(freqs),
            "phase_span_deg": math.degrees(max(unwrapped) - min(unwrapped)) if unwrapped else None,
            "monotonic": mono,
        }
        if mono is False:
            warnings.append("I/Q unwrapped phase is not monotonic over the exported frequency grid.")

    if vphs_col:
        _, vphs = summarize_by_frequency(rows, "VPHS", "frequency")
        mono = monotonic(vphs)
        clipped = sum(1 for value in vphs if value <= 0.03 or value >= 1.77)
        summary["ad8302_vphs"] = {
            "points": len(vphs),
            "min_V": min(vphs) if vphs else None,
            "max_V": max(vphs) if vphs else None,
            "monotonic": mono,
            "near_clip_points": clipped,
        }
        if mono is False:
            warnings.append("AD8302 VPHS is not monotonic; frequency inversion may be ambiguous.")
        if clipped:
            warnings.append("AD8302 VPHS has values near clipping/saturation.")

    if vmag_col:
        _, vmag = summarize_by_frequency(rows, "VMAG", "frequency")
        clipped = sum(1 for value in vmag if value <= 0.03 or value >= 1.77)
        summary["ad8302_vmag"] = {
            "points": len(vmag),
            "min_V": min(vmag) if vmag else None,
            "max_V": max(vmag) if vmag else None,
            "near_clip_points": clipped,
        }
        if clipped:
            warnings.append("AD8302 VMAG has values near clipping/saturation.")

    if not (i_col and q_col) and not vphs_col:
        warnings.append("No recognized phase readout found; expected I/Q or VPHS.")
    if not amp_col and not vmag_col:
        warnings.append("No recognized amplitude readout found; expected RF RMS/power or VMAG.")

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--output", type=Path, help="Optional JSON output path.")
    parser.add_argument("--strict", action="store_true", help="Exit nonzero when warnings are present.")
    args = parser.parse_args()

    summary = audit(args.csv_path)
    payload = json.dumps(summary, indent=2)
    if args.output:
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    if args.strict and summary["warnings"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
