"""Shared CSV contract for measurement sweeps and frequency responses."""
import csv
import math
import re

PER_GHZ = {"Hz": 1e9, "kHz": 1e6, "MHz": 1e3, "GHz": 1.0}
AXES = {
    "input_power_dbm", "rf_power_dbm", "power_dbm", "optical_power_dbm",
    "channel", "channel_id", "channel_index", "setting", "filter_setting",
    "bias", "bias_v", "bias_setting", "scheme", "modulation", "detection",
    "sweep_id", "run_id", "excitation", "delay_ps", "dispersion_ps_nm",
    "wavelength_nm", "seed", "configuration", "split", "direction",
}


def add_sweep_arguments(parser, *, path_option=False):
    parser.add_argument("--frequency", help="Frequency column, e.g. IF_MHz")
    parser.add_argument("--frequency-unit", choices=PER_GHZ, help="Required for a unitless header")
    parser.add_argument("--group", nargs="+", default=[], help="Columns identifying each trace")
    privacy = parser.add_mutually_exclusive_group()
    privacy.add_argument("--share", action="store_true",
                         help="Only report counts and diagnostic warnings for public feedback")
    if path_option:
        privacy.add_argument("--include-path", action="store_true",
                             help="Include the absolute input path in a private report")


def share_summary(mode, reports):
    """Allowlist diagnostics. Group labels, headers and measured values stay local."""
    groups = []
    for index, report in enumerate(reports, start=1):
        item = dict(index=index, warnings=report["warnings"])
        if "rows" in report:
            item["rows"] = report["rows"]
        if "analog" in report:
            item["gain_mismatch_count"] = len(report["analog"]["gain_mismatch_rows"])
        groups.append(item)
    return dict(mode=mode, groups=groups)


def diagnostic(exc, share):
    """Do not echo OS paths, malformed values or private group names in a shared error."""
    if isinstance(exc, OSError):
        return f"{type(exc).__name__}: check input and output files and permissions"
    if share:
        row = re.match(r"row [0-9]+:", str(exc))
        return (row[0] + " " if row else "") + "Check CSV and options locally without --share"
    return str(exc)


def number(raw, column, line):
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ValueError(f"row {line}: invalid number in {column}") from None
    if not math.isfinite(value):
        raise ValueError(f"row {line}: non-finite number in {column}")
    return value


def frequency_axis(columns, name, unit, optional=False):
    if not name:
        candidates = [c for c in columns if re.fullmatch(
            r"(?:frequency|rf_frequency|frequency_true|RF|IF)(?:_(?:GHz|MHz|kHz|Hz))?", c)]
        if not candidates and optional and unit is None:
            return None, None
        if len(candidates) != 1:
            raise ValueError(f"Select one --frequency column from {columns}")
        name = candidates[0]
    if name not in columns:
        raise ValueError(f"Missing column {name}")
    suffix = name.rsplit("_", 1)[-1]
    if suffix in PER_GHZ:
        if unit and unit != suffix:
            raise ValueError(f"Frequency unit {unit} conflicts with {name}")
        unit = suffix
    if unit not in PER_GHZ:
        raise ValueError(f"Specify --frequency-unit for {name}")
    return name, unit


def read_sweeps(path, frequency=None, frequency_unit=None, group=(), *, allow_power_only=False):
    """Return raw rows with source line numbers and a normalized GHz axis."""
    traces = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames or []
        if not columns or len(set(columns)) != len(columns):
            raise ValueError("Missing or duplicate CSV headers")
        power_pair = {"input_power_dBm", "output_power_dBm"}.issubset(columns)
        name, unit = frequency_axis(columns, frequency, frequency_unit,
                                    optional=allow_power_only and power_pair)
        if name in group or len(set(group)) != len(group):
            raise ValueError("Use distinct non-frequency columns for --group")
        for c in group:
            if c not in columns:
                raise ValueError(f"Missing column {c}")
        for row in reader:
            line = reader.line_num
            if None in row or None in row.values():
                raise ValueError(f"row {line}: column count differs from header")
            keys = tuple(row[c].strip() for c in group)
            if not all(keys):
                raise ValueError(f"row {line}: blank group value")
            for c in columns:
                if c.lower() in AXES and c.endswith(("_dBm", "_V", "_ps", "_ps_nm", "_nm")):
                    number(row[c], c, line)
            f = number(row[name], name, line) / PER_GHZ[unit] if name else None
            traces.setdefault(keys, []).append((line, f, row))
    if not traces:
        raise ValueError("No data rows")
    return columns, name, unit, traces


def check_conditions(columns, rows, group):
    """Do not combine distinct experimental conditions into a frequency trace."""
    for c in columns:
        if c in group or c.lower() not in AXES:
            continue
        values = {r[c].strip() for _, _, r in rows}
        if len(values) > 1:
            raise ValueError(f"Varying {c}: include it in --group to separate traces")
