"""End-to-end checks with site packages disabled, including a separate Bessel solution."""
import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "examples" / "01-imdd-link" / "simulate.py"


def run_example(folder, *args):
    out = Path(folder)
    command = [sys.executable, "-I", "-S", "-B", str(SCRIPT), "--out", str(out), *args]
    result = subprocess.run(command, capture_output=True, text=True, cwd=out.parent)
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads((out / "summary.json").read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return [{k: float(v) for k, v in row.items()} for row in csv.DictReader(stream)]


class IMDDTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name, "imdd")
        self.summary = run_example(self.out)

    def test_time_samples_and_dc(self):
        summary = self.summary
        rows = read_csv(self.out / "waveform.csv")
        self.assertEqual(len(rows), summary["sample_count"])
        self.assertAlmostEqual(rows[1]["time_ns"] * 1e-9 * summary["sample_rate_Hz"], 1)
        self.assertAlmostEqual(rows[0]["drive_V"], 0.1)
        self.assertLess(rows[0]["load_ac_mV"], 0)
        self.assertAlmostEqual(math.fsum(r["load_ac_mV"] for r in rows), 0)
        self.assertAlmostEqual(summary["operating_point"]["pd_dc_mA"], 1.264911064067)
        for row in rows:
            self.assertAlmostEqual(row["pd_current_mA"], 0.8 * row["pd_input_mW"])
            self.assertAlmostEqual(row["pd_input_mW"], 10**(-2/10) * row["mzm_output_mW"])

    def test_harmonic_solution_over_full_sweep(self):
        sweep = read_csv(self.out / "sweep.csv")
        self.assertEqual([r["input_power_dBm"] for r in sweep], list(range(-30, 13)))
        # At quadrature the exact fundamental current is 2 Idc J1(pi Vpk / Vpi).
        # Evaluate J1 with its real power series. Here the argument stays below one.
        dc = 0.8 * 0.01 * 10**(-5/10) / 2
        for r in sweep:
            vpk = math.sqrt(100 * 10**((r["input_power_dBm"] - 30) / 10))
            u = math.pi * vpk / 8
            j1 = sum((-1)**k * u**(2*k+1) / (math.factorial(k) * math.factorial(k+1))
                     for k in range(12))
            p_mw = 1000 * 50 * (2*dc*j1)**2 / 2
            self.assertAlmostEqual(r["output_power_dBm"], 10 * math.log10(p_mw), places=9)
        self.assertLess(sweep[0]["compression_dB"], 0.001)
        self.assertGreater(sweep[-1]["compression_dB"], 1)

    def test_noise_and_attenuation(self):
        point = self.summary["operating_point"]
        noise = self.summary["noise_current_psd_A2_per_Hz"]
        self.assertAlmostEqual(noise["thermal"] / 1e-22, 3.20310568)
        self.assertAlmostEqual(noise["shot"] / 1e-22, 4.053221902)
        self.assertAlmostEqual(noise["rin"] / 1e-22, 5.059644256)
        self.assertAlmostEqual(point["snr_dB"], 66.0213123979)
        longer = run_example(self.out.parent / "longer", "--fiber-km", "20")["operating_point"]
        self.assertAlmostEqual(longer["gain_dB"] - point["gain_dB"], -4)
        self.assertAlmostEqual(longer["pd_dc_mA"] / point["pd_dc_mA"], 10**(-2/10))

    def test_analog_csv_contract(self):
        result = subprocess.run(
            [sys.executable, "-B", "-S", str(ROOT / "scripts" / "check_mwp_export.py"),
             str(self.out / "sweep.csv"), "--strict"], capture_output=True, text=True,
            cwd=self.out)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["mode"], "analog")
        self.assertEqual(report["rows"], 43)
        self.assertEqual(report["warnings"], [])

    def test_reuse_cannot_mix_datasets_or_plots(self):
        self.assertEqual(self.summary["skill_version"], (ROOT / "VERSION").read_text().strip())
        for ext in ("png", "pdf", "svg"):
            (self.out / ("imdd." + ext)).write_bytes(b"previous figure")
        before = {p.name: p.read_bytes() for p in self.out.iterdir()}
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), "--out", str(self.out),
                               "--fiber-km", "20"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--out", proc.stderr)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.out.iterdir()})

    def test_no_partial_output_on_plot_failure(self):
        target = self.out.parent / "missing-matplotlib"
        proc = subprocess.run([sys.executable, "-I", "-B", "-S", str(SCRIPT),
                               "--plot", "--out", str(target)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("requirements-plot.txt", proc.stderr)
        self.assertFalse(target.exists())
        self.assertEqual(list(self.out.parent.glob(".imdd-*")), [])
        self.assertEqual(run_example(target)["operating_point"], self.summary["operating_point"])
