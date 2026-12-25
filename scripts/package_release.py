#!/usr/bin/env python3
"""Deterministic release zip: sorted entries, fixed timestamps.
Two consecutive builds must be byte-identical. The 32MB raw list snapshot
and fetch logs are excluded; frame.json + dependents snapshot ship so
analysis reproduces offline."""
import hashlib, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
INCLUDE_DIRS = ["src", "tests", "scripts", "data", "paper", "figures",
                "results", "research", "handoff", "review"]
INCLUDE_FILES = ["README.md", "RESULTS_SUMMARY.md", "SPEC_FREEZE.md",
                 "UNIT_TEST_REPORT.md", "pyproject.toml", "LICENSE"]
SKIP_SUFFIXES = {".pyc", ".aux", ".log", ".out"}
SKIP_NAMES = {"list_abandoned_raw.json", "census_stdout.log",
              "census_fetch.log"}

def collect():
    files = [ROOT / f for f in INCLUDE_FILES if (ROOT / f).exists()]
    for d in INCLUDE_DIRS:
        for p in sorted((ROOT / d).rglob("*")):
            if p.is_file() and p.suffix not in SKIP_SUFFIXES \
                    and p.name not in SKIP_NAMES \
                    and "__pycache__" not in p.parts:
                files.append(p)
    return sorted(files, key=lambda p: str(p.relative_to(ROOT)))

def build(out):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in collect():
            info = zipfile.ZipInfo(str(p.relative_to(ROOT)),
                                   date_time=(2026, 12, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes())
    data = Path(out).read_bytes()
    return len(data), hashlib.sha256(data).hexdigest(), len(collect())

if __name__ == "__main__":
    out = ROOT / "release/P082_RELEASE.zip"
    out.parent.mkdir(exist_ok=True)
    size, sha, n = build(out)
    size2, sha2, _ = build(ROOT / "release/P082_RELEASE.check.zip")
    assert sha == sha2, "non-deterministic build"
    (ROOT / "release/P082_RELEASE.check.zip").unlink()
    info = (f"P082_RELEASE.zip entries={n} bytes={size} sha256={sha} "
            f"deterministic_two_builds=yes\n")
    (ROOT / "release/RELEASE_INFO.txt").write_text(info)
    print(info.strip())
