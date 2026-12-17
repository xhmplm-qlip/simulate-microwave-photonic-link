"""Release checks use only synthetic failures and disposable copies."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import release
finally:
    sys.path.pop(0)


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = release.collect(ROOT)
        cls.version, cls.day = release.check_metadata(cls.files)
        cls.archive = release.build(cls.files, cls.day)

    def test_version_tag_and_citation_drift(self):
        release.check_metadata(self.files, "v" + self.version)
        with self.assertRaisesRegex(ValueError, "tag"):
            release.check_metadata(self.files, "v0.0.0-invalid")
        with self.assertRaisesRegex(ValueError, "MIT"):
            release.check_metadata({**self.files, "LICENSE": self.files["LICENSE"][:65]})
        for name in ("CHANGELOG.md", "README.md", "README.zh-CN.md", "CITATION.cff", "CITATION.bib"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                edited = self.files[name].replace(self.version.encode(), b"0.0.0")
                release.check_metadata({**self.files, name: edited})

    def test_reproducible_zip_and_local_exclusions(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = release.verify(self.archive, self.files, Path(tmp).resolve())
            (folder / ".env").write_text("local only")
            (folder / "measurement.csv").write_text("private")
            readme = folder / "README.md"
            readme.write_bytes(self.files["README.md"].replace(b"\n", b"\r\n"))
            collected = release.collect(folder)
            self.assertEqual(collected, self.files)
            self.assertEqual(release.build(collected, self.day), self.archive)

    def test_required_file_and_unsafe_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = release.verify(self.archive, self.files, Path(tmp).resolve())
            path = folder / "release-files.txt"
            text = path.read_text(encoding="utf-8")
            for name in ("../outside.md", "/absolute.txt", ".git/config", "VERSION",
                         "private.osd", "local.csv", "missing.py"):
                path.write_text(text + "\n" + name, encoding="utf-8")
                with self.subTest(name=name), self.assertRaises(ValueError):
                    release.collect(folder)
            path.write_text(text.replace("LICENSE\n", ""), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "omitted"):
                release.collect(folder)

    def test_sensitive_content_rejected_without_echo(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = release.verify(self.archive, self.files, Path(tmp).resolve())
            for marker in ("person" + "@example.org", "C" + ":/" + "Users/researcher/file",
                           "ghp_" + "x" * 30, "password" + '="local-private"'):
                (folder / "README.md").write_text(marker, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "private content") as result:
                    release.collect(folder)
                self.assertNotIn(marker, str(result.exception))
            with self.assertRaises(ValueError):
                release.check_preview(self.files[release.PREVIEW] + b"memo")

    def test_tampered_zip_and_existing_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            edited = release.build({**self.files, "README.md": b"changed"}, self.day)
            extra = BytesIO(self.archive)
            with ZipFile(extra, "a") as z:
                z.writestr("../outside.md", "unexpected")
            for payload in (edited, extra.getvalue()):
                with self.assertRaises(ValueError):
                    release.verify(payload, self.files, root)
                self.assertFalse(list(root.iterdir()))
            release.save(root, "trial.zip", self.archive)
            original = (root / "trial.zip.sha256").read_text()
            self.assertEqual(original, sha256(self.archive).hexdigest() + "  trial.zip\n")
            with self.assertRaisesRegex(ValueError, "existing release"):
                release.save(root, "trial.zip", edited)
            self.assertEqual((root / "trial.zip").read_bytes(), self.archive)
            self.assertEqual((root / "trial.zip.sha256").read_text(), original)

    def test_recipient_paths_and_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "private-folder"
            folder.mkdir()
            package = folder / "trial.zip"
            for missing in (package, folder / "trial.zip.sha256"):
                with self.assertRaises(ValueError) as result:
                    release.read_release(package, package.name)
                self.assertIn("Missing " + missing.name, str(result.exception))
                self.assertNotIn(folder.name, str(result.exception))
                missing.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                release.read_release(package, package.name)
