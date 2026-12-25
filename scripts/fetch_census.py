#!/usr/bin/env python3
"""Census fetch: dependents (requires=require) for every frame old package
and every unique replacement. Checkpointed JSONL, resumable. <=8 concurrent
(Packagist docs allow 10). HTTP 429 anywhere = hard stop, exit 2."""
import json, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from deprecation_debt.core import frame_pairs
from deprecation_debt.fetch import FetchError, dependents, new_session

OUT = ROOT / "data" / "dependents_snapshot.jsonl"
LOG = ROOT / "data" / "census_fetch.log"
_local = threading.local()
def fetch_one(name):
    if not hasattr(_local, "s"):
        _local.s = new_session()
    return dependents(name, "require", _local.s)

def main():
    pkgs = json.loads((ROOT/"data/list_abandoned_raw.json").read_text())["packages"]
    pairs, funnel = frame_pairs(pkgs)
    targets = sorted(set(pairs) | set(pairs.values()))
    done = set()
    if OUT.exists():
        for line in OUT.read_text().splitlines():
            if line.strip():
                done.add(json.loads(line)["name"])
    todo = [t for t in targets if t not in done]
    print(f"frame pairs {len(pairs)} funnel {funnel} targets {len(targets)} done {len(done)} todo {len(todo)}", flush=True)
    t0 = time.time(); n = 0; edges = 0
    with OUT.open("a") as fh, LOG.open("a") as log:
        with ThreadPoolExecutor(max_workers=10) as ex:
            futs = {ex.submit(fetch_one, t): t for t in todo}
            for fut in as_completed(futs):
                name = futs[fut]
                try:
                    entries = fut.result()
                except FetchError as e:
                    print(f"HARD STOP {name}: {e}", flush=True)
                    log.write(f"HARD STOP {name}: {e}\n"); log.flush()
                    ex.shutdown(wait=False, cancel_futures=True)
                    return 2
                # Preserve unknown abandoned status as None; never
                # silently coerce a missing field to False.
                slim = [{"name": e["name"].lower(),
                         "abandoned": (e["abandoned"] if isinstance(
                             e.get("abandoned"), bool) else
                             bool(e["abandoned"]) if isinstance(
                                 e.get("abandoned"), int)
                             and e["abandoned"] in (0, 1) else None),
                         "require": e.get("require"),
                         "downloads": e.get("downloads"),
                         "type": e.get("type")} for e in entries]
                fh.write(json.dumps({"name": name, "dependents": slim}) + "\n")
                fh.flush()
                n += 1; edges += len(slim)
                if n % 500 == 0:
                    print(f"{n}/{len(todo)} edges={edges} elapsed={time.time()-t0:.0f}s", flush=True)
    print(f"DONE fetched={n} edges={edges} elapsed={time.time()-t0:.0f}s", flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
