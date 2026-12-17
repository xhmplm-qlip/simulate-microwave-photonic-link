"""Check a local release from an explicit file list, without Git or network access."""
import argparse
from datetime import date
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
NAME = "simulate-microwave-photonic-link"
PREVIEW = "examples/01-imdd-link/preview.png"
REQUIRED = {
    "release-files.txt", "LICENSE", "VERSION", "CHANGELOG.md", "CITATION.cff", "CITATION.bib",
    "README.md", "README.zh-CN.md", "CONTRIBUTING.md", "CONTRIBUTING.zh-CN.md", "SKILL.md",
    "entrypoints/analyze-microwave-photonics/SKILL.md", "scripts/doctor.py", "scripts/release.py",
    "tests/test_exports.py", "tests/test_imdd.py", "tests/test_install.py", "tests/test_skill.py",
    "tests/test_release.py", ".github/workflows/check.yml", "tests/trigger_cases.csv", PREVIEW,
}
PRIVATE = re.compile(
    r"(?i)(?:\b[a-z]:[\\/]|/(?:home|Users|Volumes|mnt)/[^/\s]+/|file:/{2}|"
    r"[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|(?:gh[pousr]_|github_pat_|sk-)[\w-]{20,}|"
    r"-----BEGIN [\w ]*PRIVATE KEY-----|https?://[^/\s:@]+:[^/\s@]+@|"
    r"(?:api[_-]?key|access[_-]?token|password)\s*[:=]\s*['\"][^'\"]{6,}['\"])"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_preview(data):
    """Allow pixels, dimensions and resolution. Reject extra image metadata."""
    require(data.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid preview PNG")
    pos = 8
    while pos + 12 <= len(data):
        kind = data[pos+4:pos+8]
        require(kind in (b"IHDR", b"IDAT", b"pHYs", b"IEND"), "Review preview metadata")
        pos += int.from_bytes(data[pos:pos+4], "big") + 12
        if kind == b"IEND" and pos == len(data):
            return
    raise ValueError("Invalid preview length")


def collect(root):
    """Load only reviewed regular files. Local results never enter the archive by glob."""
    manifest = root / "release-files.txt"
    require(not manifest.is_symlink(), "Invalid manifest")
    files = {}
    seen = set()
    for name in manifest.read_text(encoding="utf-8").splitlines():
        path = PurePosixPath(name)
        require(name and re.fullmatch(r"[a-zA-Z0-9_./-]+", name) and path.as_posix() == name
                and not path.is_absolute() and ".." not in path.parts and ".git" not in path.parts
                and name.casefold() not in seen, "Unsafe or duplicate manifest entry")
        seen.add(name.casefold())
        require(name in {"LICENSE", "VERSION", ".gitignore", PREVIEW, "tests/trigger_cases.csv"}
                or path.suffix in {".py", ".md", ".txt", ".ps1", ".yaml", ".yml", ".bib", ".cff"},
                "Unapproved file type in manifest")
        source = root / name
        require(source.is_file() and source.resolve() == source and not source.is_symlink(),
                f"Missing or linked release member: {name}")
        blob = source.read_bytes()
        require(blob, f"Empty release member: {name}")
        if name == PREVIEW:
            check_preview(blob)
        else:
            text = blob.decode("utf-8").replace("\r\n", "\n")
            match = PRIVATE.search(text)
            if match:
                line = text.count("\n", 0, match.start()) + 1
                raise ValueError(f"Review private content in {name}, line {line}")
            require("\0" not in text, f"Binary content in {name}")
            blob = text.encode("utf-8")
        files[name] = blob
    require(REQUIRED <= files.keys(), "Required release member omitted from manifest")
    return files


def check_metadata(files, tag=None):
    def read(name):
        return files[name].decode("utf-8")

    version = read("VERSION").strip()
    require(re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-z0-9]+(?:\.[a-z0-9]+)*)?", version),
            "Invalid VERSION")
    require(tag is None or tag == "v" + version, "Git tag must match VERSION")
    header = re.search(r"^## (\S+) · (\d{4}-\d{2}-\d{2})$", read("CHANGELOG.md"), re.M)
    require(header and header[1] == version, "Update the latest CHANGELOG entry")
    day = date.fromisoformat(header[2])
    # SPDX MIT text with the approved attribution, independent of line wrapping.
    license_hash = sha256(" ".join(read("LICENSE").split()).encode()).hexdigest()
    require(license_hash == "3ef5196c6e25932a77a4460c0e076df13450882fafc080acdd1c3dc08fad4474",
            "Check the complete MIT license and attribution")
    cff = read("CITATION.cff").splitlines()
    for field in ('cff-version: "1.2.0"', 'type: software', '  - name: "xhmplm-qlip"',
                  'license: MIT', f'version: "{version}"', f'date-released: "{day}"'):
        require(cff.count(field) == 1, "Check CITATION.cff version, date and attribution")
    bib = read("CITATION.bib")
    for field, value in (("author", "{xhmplm-qlip}"), ("year", str(day.year)), ("version", version),
                         ("note", f"Computer software, version {version}")):
        pattern = rf"^\s*{field}\s*=\s*\{{{re.escape(value)}\}},?\s*$"
        require(re.search(pattern, bib, re.M), f"Update {field} in CITATION.bib")
    for name in ("README.md", "README.zh-CN.md"):
        require(f"xhmplm-qlip ({day.year})" in read(name) and f"(Version {version})" in read(name),
                f"Update the citation in {name}")
    for name in ("CONTRIBUTING.md", "CONTRIBUTING.zh-CN.md"):
        require(f"{NAME}-v{version}.zip" in read(name), f"Update archive example in {name}")
    return version, day


def build(files, day):
    payload = BytesIO()
    with ZipFile(payload, "w") as archive:
        for path, data in sorted(files.items()):
            info = ZipInfo(f"{NAME}/{path}", (day.year, day.month, day.day, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    return payload.getvalue()


def checksum(payload, filename):
    return f"{sha256(payload).hexdigest()}  {filename}\n".encode("ascii")


def read_release(path, filename):
    require(path.name == filename, f"Expected release filename {filename}")
    sidecar = path.with_suffix(".zip.sha256")
    require(path.is_file(), f"Missing {filename}. Pass the ZIP location to --verify.")
    require(sidecar.is_file(), f"Missing {sidecar.name}. Place it beside the ZIP.")
    payload = path.read_bytes()
    require(sidecar.read_bytes() == checksum(payload, filename), "SHA-256 mismatch")
    return payload


def verify(payload, files, folder):
    """Validate every name and byte against the local source before extraction."""
    with ZipFile(BytesIO(payload)) as archive:
        expected = [f"{NAME}/{p}" for p in sorted(files)]
        require(not archive.comment and archive.namelist() == expected, "Unexpected ZIP contents")
        for info, name in zip(archive.infolist(), sorted(files)):
            require(not info.extra and not info.comment and info.external_attr >> 16 == 0o100644
                    and info.file_size == len(files[name]) and archive.read(info) == files[name],
                    f"ZIP mismatch: {name}")
        archive.extractall(folder)
    return folder / NAME


def save(directory, filename, payload):
    directory.mkdir(parents=True, exist_ok=True)
    targets = [(directory / filename, payload),
               (directory / (filename + ".sha256"), checksum(payload, filename))]
    for path, data in targets:
        require(not path.is_symlink() and (not path.exists() or path.read_bytes() == data),
                "Output differs from an existing release. Use a new directory or version.")
    for path, data in targets:
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(data)
        require(path.read_bytes() == data, "Failed to verify written release")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--out", type=Path, help="Write the tested ZIP and SHA-256 file here")
    action.add_argument("--verify", type=Path, help="Check a ZIP and its .sha256 against this tree")
    parser.add_argument("--plot", action="store_true", help="Require full Times New Roman rendering")
    args = parser.parse_args()
    try:
        files = collect(ROOT)
        tag = os.environ.get("GITHUB_REF_NAME") if os.environ.get("GITHUB_REF_TYPE") == "tag" else None
        version, day = check_metadata(files, tag)
        filename = f"{NAME}-v{version}.zip"
        payload = read_release(args.verify, filename) if args.verify else build(files, day)
        print(f"[PASS] {version}, {len(files)} release files and citation checks", flush=True)
        with TemporaryDirectory(prefix="mwp-release-") as tmp:
            root = verify(payload, files, Path(tmp) / "试用 project")
            python = [sys.executable, "-X", "utf8", "-B"]
            doctor = ["scripts/doctor.py", "--plot"] if args.plot else ["scripts/doctor.py"]
            subprocess.run([*python, *doctor], cwd=root, check=True)
            subprocess.run([*python, "-I", "-S", "-m", "unittest", "discover", "-s", "tests"],
                           cwd=root, check=True)
        if args.out:
            save(args.out, filename, payload)
        print("[PASS] Tested extracted archive")
        print(checksum(payload, filename).decode().strip())
    except (ValueError, BadZipFile, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"[FAIL] {exc if isinstance(exc, ValueError) else type(exc).__name__}\n")


if __name__ == "__main__":
    main()
