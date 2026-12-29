"""Run what the web app's pages open with, so that a demo starts on saved results instead of a wait.

    python -I tools/warm_web.py --api http://127.0.0.1:5000            every validation site
    python -I tools/warm_web.py --api ... --only explorer change       some pages only
    python -I tools/warm_web.py --api ... --sites mandya_city

The server has to be running (python app.py). Everything goes through its public API with the settings each page starts
with, so the results land in web_cache/ under the keys the pages ask for. A run that is already saved costs nothing; a
fresh one takes 5 to 40 seconds on a laptop CPU. Worth repeating after a change to the code that makes the results
(their cache version goes up) or to the default weights.

    layers       the map pictures of every site on the site list
    explorer     a drawn 25% cloud on the newest date, all three ways to handle the gap
    real         the newest real cloudy date, the same three ways
    change       first against last date, from Dynamic World's maps and from the classifier
    provenance   the screening of all dates, with its ablation; the --open site runs last, because the Provenance page
                 opens on the newest saved run of a validation site
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Sequence, Tuple
from urllib.parse import quote, urlencode

LAYERS = ("s2_rgb", "s2_nir", "s1_false", "dw_labels")
PAGES = ("layers", "explorer", "real", "change", "provenance")
MAX_PROVENANCE_DATES = 8

Job = Tuple[str, str, Optional[Dict]]  # (name, path, body of a POST or None)


def plan(aois: Sequence[Dict], pairs: Dict[str, List[Dict]], meta: Dict, pages: Sequence[str] = PAGES,
         sites: Optional[Sequence[str]] = None, last: str = "") -> List[Job]:
    """The requests, in order. ``aois`` and ``pairs`` are what /aois and /realclouds answer."""
    chosen = [a for a in aois if (a["aoi"] in sites if sites else a["split"] == "val")]
    chosen.sort(key=lambda a: (a["aoi"] == last, a["aoi"]))
    cloud = meta["cloud"]["default"]
    model = {"methods": [m["id"] for m in meta["methods"]], "fusion_ckpt": "default", "classifier_ckpt": "default"}
    jobs: List[Job] = []
    if "layers" in pages:
        for a in (chosen if sites else aois):
            for d in a["dates"]:
                jobs += [(f"layer {a['aoi']} {d} {k}", f"/api/web/layer/{quote(a['aoi'])}/{quote(d)}/{k}.png", None)
                         for k in LAYERS if k != "dw_labels" or d in a["dw_dates"]]
    for a in chosen:
        name, dates = a["aoi"], a["dates"]
        if "explorer" in pages:
            jobs.append((f"explorer {name} {dates[-1]}", "/api/web/compare",
                         {"aoi": name, "date": dates[-1], "cloud": cloud, "seed": 0, **model}))
        if "real" in pages and pairs.get(name):
            t = pairs[name][-1]["t"]
            jobs.append((f"real cloud {name} {t}", "/api/web/realcompare", {"aoi": name, "t": t, **model}))
        if len(dates) < 2:
            continue
        if "change" in pages:
            for source in ("dw", "classifier"):
                q = urlencode({"aoi": name, "d1": dates[0], "d2": dates[-1], "source": source})
                jobs.append((f"change {name} {source}", f"/api/web/change?{q}", None))
        if "provenance" in pages:
            q = urlencode({"aoi": name, "dates": ",".join(dates[-MAX_PROVENANCE_DATES:])})
            jobs.append((f"provenance {name}", f"/api/web/provenance?{q}", None))
            jobs.append((f"ablation {name}", f"/api/web/ablation?{q}", None))
    return jobs


def ask(api: str, path: str, body: Optional[Dict] = None, timeout: float = 900) -> bytes:
    req = urllib.request.Request(api.rstrip("/") + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def attempt(api: str, job: Job) -> Tuple[str, float, Optional[str]]:
    name, path, body = job
    t0 = time.time()
    try:
        ask(api, path, body)
        return name, time.time() - t0, None
    except urllib.error.HTTPError as e:
        return name, time.time() - t0, f"HTTP {e.code}: {e.read()[:200].decode('utf-8', 'replace')}"
    except (urllib.error.URLError, OSError) as e:
        return name, time.time() - t0, str(e)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--api", default="http://127.0.0.1:5000", help="the running server")
    ap.add_argument("--only", nargs="+", choices=PAGES, default=list(PAGES))
    ap.add_argument("--sites", nargs="+", help="these sites instead of the validation sites")
    ap.add_argument("--open", default="madikeri_forest_town", help="the site the Provenance page should open on")
    a = ap.parse_args(argv)
    try:
        aois = json.loads(ask(a.api, "/api/web/aois", timeout=60))["aois"]
        pairs = json.loads(ask(a.api, "/api/web/realclouds", timeout=60))["pairs"]
        meta = json.loads(ask(a.api, "/api/web/meta", timeout=60))
    except (urllib.error.URLError, OSError) as e:
        print(f"no answer from {a.api} ({e}); start the server first: python app.py")
        return 2
    jobs = plan(aois, pairs, meta, a.only, a.sites, a.open)
    quick = [j for j in jobs if j[0].startswith("layer ")]
    slow = [j for j in jobs if not j[0].startswith("layer ")]
    failed, t0 = [], time.time()
    if quick:
        with ThreadPoolExecutor(6) as pool:  # small pictures: a few at a time, as a page asks for them
            failed += [(n, err) for n, _, err in pool.map(lambda j: attempt(a.api, j), quick) if err]
        print(f"{len(quick)} map pictures, {time.time() - t0:.0f} s", flush=True)
    for j in slow:  # one after another: each run uses all the cores it can get
        name, secs, err = attempt(a.api, j)
        print(f"{'FAILED' if err else 'ok':6s} {secs:6.1f} s  {name}{'  ' + err if err else ''}", flush=True)
        if err:
            failed.append((name, err))
    print(f"{len(jobs) - len(failed)} of {len(jobs)} ready, {time.time() - t0:.0f} s")
    for name, err in failed:
        print(f"  {name}: {err}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
