#!/usr/bin/env python3
"""Slim audit summary for review attachments: all 60 cases with their
manual notes, without the full declaration-state payloads (those stay
in data/manual_audit.json in the release zip)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
audit = json.loads((ROOT / "data/manual_audit.json").read_text())
summary = json.loads((ROOT / "results/summary.json").read_text())["audit"]
out = {"summary": summary,
       "note": "Slim version of data/manual_audit.json: every case and "
               "manual_note retained; declaration-state payloads omitted.",
       "cases": [{k: c.get(k) for k in
                  ("edge_class", "old", "new", "downstream", "version",
                   "version_kind", "agree", "manual_note")}
                 for c in audit["cases"]]}
path = ROOT / "data/manual_audit_summary.json"
path.write_text(json.dumps(out, indent=1, sort_keys=True))
print(f"audit summary: {len(out['cases'])} cases, {path.stat().st_size} bytes")
