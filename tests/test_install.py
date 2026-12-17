"""Run first-use checks without site packages or a simulator session."""
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
DOCTOR = ROOT / "scripts" / "doctor.py"


class InstallTests(unittest.TestCase):
    def test_doctor_without_plotting_packages(self):
        with tempfile.TemporaryDirectory() as folder:
            cwd = Path(folder, "研究 project")
            cwd.mkdir()
            for flags, status in (([], 0), (["--plot"], 1)):
                check = subprocess.run([sys.executable, "-I", "-B", "-S", str(DOCTOR), *flags],
                                       cwd=cwd, capture_output=True, text=True)
                self.assertEqual(check.returncode, status, check.stdout + check.stderr)
                self.assertIn((ROOT / "VERSION").read_text().strip(), check.stdout)
                self.assertIn("[PASS] CSV", check.stdout)
                self.assertIn("requirements-plot.txt", check.stdout)
                self.assertNotIn(str(cwd), check.stdout)
                self.assertNotIn("Traceback", check.stderr)
            self.assertFalse(list(cwd.iterdir()))

    def test_incomplete_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            scripts = Path(folder) / "scripts"
            scripts.mkdir()
            target = shutil.copy2(DOCTOR, scripts)
            check = subprocess.run([sys.executable, "-B", "-S", str(target)], cwd=folder,
                                   capture_output=True, text=True)
            self.assertEqual(check.returncode, 1)
            self.assertIn("SKILL.md", check.stdout)
            self.assertNotIn(folder, check.stdout + check.stderr)

    def test_check_matched_font_instead_of_family_only(self):
        mpl = Mock()
        face = mpl.font_manager.get_font.return_value
        face.family_name = "Times New Roman"
        with patch.dict(sys.modules, {"matplotlib": mpl}):
            check = runpy.run_path(str(ROOT / "scripts/paper_figure.py"))["check_face"]
        face.get_sfnt_table.return_value = {"usWeightClass": 400, "fsSelection": 64}
        check("normal")
        with self.assertRaisesRegex(ValueError, "Bold"):
            check("bold")
        face.get_sfnt_table.return_value = {"usWeightClass": 700, "fsSelection": 32}
        check("bold")
        with self.assertRaisesRegex(ValueError, "Regular"):
            check("normal")
        face.get_sfnt_table.return_value = {"usWeightClass": 700, "fsSelection": 33}
        with self.assertRaisesRegex(ValueError, "Bold"):
            check("bold")
