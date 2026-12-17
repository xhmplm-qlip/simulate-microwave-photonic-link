"""Check a local skill installation with synthetic data. No network or simulator startup."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SIM = "examples/01-imdd-link/simulate.py"
ESSENTIAL = (
    "SKILL.md", "entrypoints/analyze-microwave-photonics/SKILL.md", "agents/openai.yaml",
    "references/modeling.md", "references/readout-calibration.md", "references/figures.md",
    "references/mwp-link-reference.md", "references/frequency-conversion.md",
    "references/export-analysis.md", "references/optisystem15.md",
    "scripts/check_passband.py", "scripts/mwp_csv.py", "scripts/check_mwp_export.py",
    "scripts/paper_figure.py", "scripts/optisystem15.ps1", "examples/01-imdd-link/plot_imdd.py",
    SIM, "requirements-plot.txt",
)


def check_files():
    missing = [name for name in ESSENTIAL if not (ROOT / name).is_file()]
    if missing:
        raise ValueError("Missing " + ", ".join(missing) + ". Extract the complete ZIP.")
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[a-z0-9.]+)?", version):
        raise ValueError("Invalid VERSION. Extract the complete ZIP.")
    return version


def invoke(work, script, *args):
    python = [sys.executable, "-B", "-X", "utf8"]
    if sys.flags.isolated:
        python.append("-I")
    elif sys.flags.no_user_site:
        python.append("-s")
    if sys.flags.no_site:
        python.append("-S")
    result = subprocess.run([*python, str(ROOT / script), *args], cwd=work, timeout=90,
                            encoding="utf-8", errors="replace", capture_output=True)
    if result.returncode:
        raise ValueError(f"{script} exited with code {result.returncode}. Check the installation.")
    return json.loads(result.stdout)


def check_core(work, version):
    summary = invoke(work, SIM, "--out", "sample")
    point = summary["operating_point"]
    if (summary["skill_version"] != version
            or not math.isclose(point["gain_dB"], -26.084300687, abs_tol=1e-6)
            or summary["sample_count"] != 256):
        raise ValueError("Unexpected 10 km IMDD reference result.")
    print("[PASS] IMDD 10 km, -26.0843 dB gain, 256 samples")
    result = invoke(work, "scripts/check_mwp_export.py", "sample/sweep.csv", "--strict")
    if result["rows"] != 43 or result["mode"] != "analog":
        raise ValueError("Unexpected IMDD sweep result.")
    (work / "trace.csv").write_text(
        "frequency_MHz,magnitude_dB\n900,-4\n1000,-2\n1100,0\n1200,-2\n1300,-4\n",
        encoding="utf-8")
    band = invoke(work, "scripts/check_passband.py", "trace.csv", "--strict")
    if not math.isclose(band[0]["bandwidth_GHz"], 0.3, abs_tol=1e-10):
        raise ValueError("Unexpected passband width.")
    print("[PASS] CSV tools, 43 power rows and 0.30 GHz passband")


def check_plot(work, required):
    status = "FAIL" if required else "WARN"
    os.environ["MPLCONFIGDIR"] = str(work / "mpl")
    try:
        import matplotlib
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            from paper_figure import check_face
        finally:
            sys.path.pop(0)
    except (ImportError, OSError, RuntimeError, ValueError):
        print(f"[{status}] Matplotlib unavailable. Run python -m pip install -r requirements-plot.txt")
        print("[SKIP] Font checks need Matplotlib")
        return False
    print("[PASS] Matplotlib", matplotlib.__version__)
    ready = True
    for weight, label in (("normal", "Regular"), ("bold", "Bold")):
        try:
            check_face(weight)
        except ValueError:
            print(f"[{status}] Install Times New Roman {label}")
            ready = False
        else:
            print(f"[PASS] Times New Roman {label}")
    if required and ready:
        invoke(work, SIM, "--plot", "--out", "paper")
        if not all((work / "paper" / ("imdd." + ext)).stat().st_size for ext in ("pdf", "svg", "png")):
            raise ValueError("Empty IMDD figure output.")
        print("[PASS] Rendered temporary PDF, SVG and PNG")
    return ready


def check_com():
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r"OptiSystem.Application\CLSID") as key:
                if winreg.QueryValueEx(key, "")[0]:
                    print("[PASS] OptiSystem COM registration found (simulator not started)")
                    return
        except OSError:
            pass
    print("[SKIP] Optional OptiSystem COM registration unavailable")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", action="store_true", help="Require and test full figure export")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        print("[FAIL] Python 3.10 or later required")
        return 1
    print("[PASS] Python", sys.version.split()[0])
    sys.dont_write_bytecode = True
    try:
        version = check_files()
        print("[PASS] Skill files, version", version)
        with tempfile.TemporaryDirectory(prefix="mwp-check-") as folder:
            work = Path(folder)
            check_core(work, version)
            ready = check_plot(work, args.plot)
        check_com()
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError, UnicodeError, KeyError) as exc:
        print(f"[FAIL] {type(exc).__name__}. Check VERSION, skill files and temporary directory access.")
        return 1
    except ValueError as exc:
        print("[FAIL]", exc)
        return 1
    return int(args.plot and not ready)


if __name__ == "__main__":
    sys.exit(main())
