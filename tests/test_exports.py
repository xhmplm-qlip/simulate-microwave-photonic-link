"""Run the public command lines on small, synthetic traces."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
VPHS = "frequency_GHz,input_power_dBm,VPHS_V,VMAG_V\n"
POWER_A = "1,-10,0.4,0.82\n2,-10,0.8,0.82\n3,-10,0.7,0.82\n4,-10,1.0,0.82\n"
POWER_B = "1,0,0.7,1.02\n2,0,0.6,1.02\n3,0,1.1,1.02\n4,0,1.2,1.02\n"
BAND = "800,-9\n900,-4\n1000,-2\n1100,0\n1200,-2\n1300,-4\n1400,-9\n"


class ExportTests(unittest.TestCase):
    def cli(self, data, *args, tool="check_mwp_export.py", status=0, error=None):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "trace.csv")
            path.write_text(data, encoding="utf-8-sig")
            result = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts" / tool), str(path), "--strict", *args],
                cwd=work, text=True, encoding="utf-8", errors="replace", capture_output=True,
            )
        self.assertEqual(result.returncode, status, result.stderr or result.stdout)
        if error:
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            return
        return json.loads(result.stdout)

    def test_no_power_pooling(self):
        data = VPHS + POWER_A + POWER_B
        self.cli(data, status=2, error="--group")
        report = self.cli(data, "--group", "input_power_dBm", status=2)
        self.assertEqual([g["group"]["input_power_dBm"] for g in report["groups"]], ["-10", "0"])
        self.assertTrue(all(g["ad8302_vphs"]["monotonic"] is False for g in report["groups"]))

    def test_incomplete_group(self):
        data = "channel," + VPHS + "".join("a," + r for r in (POWER_A + POWER_B).splitlines(True))
        self.cli(data, "--group", "channel", status=2, error="input_power_dBm")

    def test_plateau(self):
        rows = "frequency_GHz,VPHS_V\n1,0.4\n2,0.7\n3,0.7\n4,1.0\n"
        section = self.cli(rows, status=2)["ad8302_vphs"]
        self.assertTrue(section["monotonic"])
        self.assertFalse(section["strictly_monotonic"])

    def test_nonfinite_or_blank(self):
        for bad in ("NaN", "-inf", ""):
            with self.subTest(bad=bad):
                self.cli(VPHS + POWER_A.replace("0.8,", bad + ","), status=2, error="row 3")
        self.cli(VPHS + POWER_A.replace("1,-10", "inf,-10"), status=2, error="row 2")

    def test_nonfinite_group_label(self):
        self.cli(VPHS + POWER_A.replace("-10", "NaN"), "--group", "input_power_dBm",
                 status=2, error="row 2")

    def test_strict_gain_and_ambiguous_axis(self):
        data = "RF_GHz,IF_GHz,input_power_dBm,output_power_dBm,gain_dB\n3,1,-5,-12,-6\n"
        self.cli(data, status=2, error="--frequency")
        report = self.cli(data, "--frequency", "RF_GHz", status=2)
        self.assertEqual(report["analog"]["gain_mismatch_rows"], [2])

    def test_clipping_checked_before_average(self):
        data = "frequency_GHz,VPHS_V\n1,0.01\n1,0.79\n2,0.6\n3,0.7\n"
        self.assertEqual(self.cli(data, status=2)["ad8302_vphs"]["near_clip_points"], 1)

    def test_phase_wrap(self):
        points = [(1, 170), (2, 179), (2, -179), (3, -170)]
        data = "RF_GHz,I_V,Q_V,pd_rf_rms_V\n" + "".join(
            f"{f},{math.cos(math.radians(d))},{math.sin(math.radians(d))},0.7\n"
            for f, d in points
        )
        self.assertAlmostEqual(self.cli(data)["iq_phase"]["phase_span_deg"], 20)

    def test_undefined_phase(self):
        for rows in ("2,0,0\n", "2,1,0\n2,-1,0\n"):
            data = "frequency_GHz,I_V,Q_V\n1,1,1\n" + rows + "3,0,1\n"
            self.assertIsNone(self.cli(data, status=2)["iq_phase"]["phase_span_deg"])

    def test_analog_without_detector(self):
        rows = "frequency_GHz,input_power_dBm,output_power_dBm,gain_dB,noise_floor_dBm,spur_dBc\n"
        rows += "".join(f"{f},0,-10,-10,-80,-56\n" for f in range(1, 4))
        report = self.cli(rows)
        self.assertEqual(report["mode"], "analog")
        self.assertEqual(report["analog"]["gain_min_dB"], -10)
        self.assertFalse(report["warnings"])

    def test_power_only_threshold_and_axis(self):
        header = "input_power_dBm,output_power_dBm,gain_dB\n"
        rows = "-10,-30,-20.05\n-10,-13,-3.05\n-10,-22,-12.05\n-10,-30,-19.95\n"
        report = self.cli(header + rows)
        self.assertEqual(report["mode"], "analog")
        self.assertEqual(report["frequency_points"], 0)
        for field in ("frequency_unit", "frequency_min_GHz", "frequency_max_GHz"):
            self.assertIsNone(report[field])
        self.assertFalse(report["analog"]["gain_mismatch_rows"])
        report = self.cli(header + rows + "-10,-22,-12.051\n-10,-22,-11.949\n",
                          "--mode", "analog", status=2)
        self.assertEqual(report["analog"]["gain_mismatch_rows"], [6, 7])
        self.cli(header + rows, "--frequency", "RF_GHz", status=2, error="Missing column")
        self.cli(header + rows, "--frequency-unit", "MHz", status=2, error="--frequency")
        self.cli(header + rows, tool="check_passband.py", status=2, error="--frequency")
        mixed = "VPHS_V," + header + "0.5,-10,-30,-20\n"
        self.cli(mixed, status=2, error="--frequency")
        self.cli(mixed, "--mode", "detector", status=2, error="--frequency")

    def test_report_paths_and_shared_counts(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "private-name.csv"
            out = Path(folder) / "summary.json"
            file.write_text("private_column,input_power_dBm,output_power_dBm,gain_dB\n"
                            "private_group,-10,-24.1234,-12\n", encoding="utf-8")
            cmd = [sys.executable, "-B", str(ROOT / "scripts/check_mwp_export.py"), str(file),
                   "--group", "private_column", "--output", str(out), "--strict"]
            for options in ([], ["--include-path"], ["--share"]):
                with self.subTest(options=options):
                    run = subprocess.run(cmd + options, capture_output=True, text=True)
                    self.assertEqual(run.returncode, 2)
                    report = json.loads(run.stdout)
                    self.assertEqual(report, json.loads(out.read_text(encoding="utf-8")))
                    if options == ["--share"]:
                        self.assertNotIn("private", run.stdout + run.stderr)
                        self.assertNotIn("24.1234", run.stdout)
                        self.assertNotIn("path", report)
                        self.assertEqual(report["groups"][0]["gain_mismatch_count"], 1)
                    else:
                        expected = str(file.resolve()) if options else file.name
                        self.assertEqual(report["path"], expected)
            rejected = subprocess.run(cmd + ["--share", "--include-path"], capture_output=True)
            self.assertEqual(rejected.returncode, 2)
            self.assertFalse(rejected.stdout)
            self.assertIn(b"--share", rejected.stderr)

    def test_share_no_private_readings(self):
        trace = "channel,frequency_MHz,magnitude_dB\n" + "".join(
            "sample42," + row for row in BAND.splitlines(True))
        report = self.cli(trace, "--group", "channel", "--share", tool="check_passband.py")
        self.assertEqual(report, {"mode": "passband", "groups": [{"index": 1, "warnings": []}]})
        report = self.cli(VPHS + POWER_A, "--share", status=2)
        self.assertEqual(report["mode"], "detector")
        self.assertNotIn("0.82", str(report))
        self.assertTrue(report["groups"][0]["warnings"])

    def test_private_errors(self):
        with tempfile.TemporaryDirectory(prefix="private-") as folder:
            file = Path(folder) / "private-source.csv"
            for tool in ("check_passband.py", "check_mwp_export.py"):
                cmd = [sys.executable, "-B", str(ROOT / "scripts" / tool), str(file)]
                missing = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(missing.returncode, 2)
                self.assertNotIn("private-", missing.stderr)
            file.write_text("frequency_GHz,VPHS_V\n1,private-value\n", encoding="utf-8")
            for options in ([], ["--share"]):
                invalid = subprocess.run(cmd + options, capture_output=True, text=True)
                self.assertEqual(invalid.returncode, 2)
                self.assertIn("row 2", invalid.stderr)
                self.assertNotIn("private-", invalid.stdout + invalid.stderr)

    def test_frequency_units(self):
        for name, args in (("frequency_MHz", []), ("IF_MHz", ["--frequency", "IF_MHz"]),
                           ("freq", ["--frequency", "freq", "--frequency-unit", "MHz"])):
            data = name + ",magnitude_dB\n" + BAND
            out = self.cli(data, *args, tool="check_passband.py")[0]
            self.assertAlmostEqual(out["center_GHz"], 1.1)
            self.assertAlmostEqual(out["bandwidth_GHz"], 0.3)
            self.assertEqual(out["lower_bracket_GHz"], [0.9, 1.0])
        data = "frequency_Hz,VPHS_V\n1000000,0.4\n2000000,0.5\n3000000,0.6\n"
        self.assertEqual(self.cli(data)["frequency_max_GHz"], 0.003)

    def test_unknown_and_conflicting_units(self):
        for name, args in (("freq", []), ("freq_MHz", ["--frequency-unit", "GHz"])):
            self.cli(name + ",magnitude_dB\n" + BAND, "--frequency", name, *args,
                     tool="check_passband.py", status=2, error="unit")

    def test_band_edges_and_duplicate(self):
        head = "frequency_GHz,magnitude_dB\n"
        for bad in (BAND + "1400,-2\n", BAND.split("1300")[0]):
            self.cli(head + bad, tool="check_passband.py", status=2, error="error:")
        multi = self.cli(head + BAND + "1500,-1\n1600,-9\n", tool="check_passband.py", status=2)
        self.assertTrue(multi[0]["warnings"])

    def test_grouped_midpoint(self):
        rows = "channel,setting,IF_GHz,magnitude_dB\n" + "".join(
            f"{c},S,{f},{v}\n" for c in "AB" for f, v in enumerate([-60, 0, 0, 0, -60])
        )
        out = self.cli(rows, "--frequency", "IF_GHz", "--group", "channel", "setting",
                       "--edge", "midpoint", tool="check_passband.py")
        self.assertEqual([g["bandwidth_GHz"] for g in out], [3, 3])
