"""Normalised read of the saved evaluation JSON in ``logs/`` for the web app's Results page.

Read (validation split only; ``*_test.json`` files and the ``results/`` folder are never read):
    eval_*_val.json                    fusion fill quality per cloud level, bootstrap gain vs the Gaussian fill
                                       (a Stage E rescore eval_E_<name> replaces eval_<name>: see supersede_rescored)
    landcover_benchmark_*_val.json     downstream land cover (agreement with Dynamic World) per fill pipeline
    classifier_benchmark_*_val.json    classifier families x pipelines (when it exists)
    p2_*.json, e0*.json                training-run summaries (selection-slice / val metrics)
    stageA/*.json                      Stage A search runs and decider files (when they exist)
    story_*.json                       change stories (class-fraction change vs Dynamic World)
    robustness                         how far the final fill's gain carries (backend/web/robustness.py): real
                                       clouds, unseen regions and landscape types, radar missing; train + val only
    program_m                          the post-hoc search for a better fill recipe (backend/web/program_m.py)
    multidate                          the post-hoc multi-date fill (backend/web/multidate.py)
    study                              which models the study is about, its split sizes and its classifiers by name;
                                       from the code and the split file, so it holds without the weights or the scenes

Every file is parsed on its own: a missing, partial or malformed file becomes an entry in ``errors`` or
``missing`` and never takes the page down. AOI names from the test split are scrubbed from the output.
"""
from __future__ import annotations

import glob
import json
import os
import threading
from typing import Any, Dict, Iterable, List, Optional

from backend.web.cache import jsonable
from backend.web.config import WebConfig

LEVELS = ["low_10", "headline_25", "medium_30", "high_60"]
FILL_METRICS = ("psnr", "ssim", "ssim_composite", "rmse", "sam_deg")  # composite SSIM: the claims' SSIM
DISCLAIMER = ("Validation split only (the 7 test sites were scored once, in Phase 5, and are not shown in this app). Land-cover scores are agreement with "
              "Dynamic World weak labels, not ground truth. Clouds are synthetic, so fill quality is measured against "
              "the real cloud-free optical.")


def _num(x) -> Optional[float]:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _pick(d: Any, keys: Iterable[str]) -> Dict:
    d = d if isinstance(d, dict) else {}
    return {k: _num(d.get(k)) for k in keys if k in d}


def _stem(path: str, prefix: str = "", suffix: str = ".json") -> str:
    b = os.path.basename(path)
    if prefix and b.startswith(prefix):
        b = b[len(prefix):]
    return b[: -len(suffix)] if b.endswith(suffix) else b


def _ckpt_name(p) -> Optional[str]:
    if not isinstance(p, str):
        return None
    return os.path.splitext(os.path.basename(p.replace("\\", "/")))[0]


def _config(cfg: Any) -> Dict:
    keep = ("arch", "depth", "base", "fusion", "sar_branch", "head", "loss", "use_sar", "use_optical", "mask_aware",
            "patch", "iters", "protocol", "seed", "feature_dim", "context_prior")
    return {k: cfg[k] for k in keep if isinstance(cfg, dict) and k in cfg}


# ================================================================ parsers
def parse_fusion_eval(d: Dict, path: str) -> Dict:
    levels, hidden = {}, {}
    for s in d.get("scenes") or []:  # the share its cloud really hid: a level is the least it may hide
        if isinstance(s, dict) and _num(s.get("hidden_frac")) is not None:
            hidden.setdefault(s.get("level"), []).append(s["hidden_frac"])
    for lv, L in (d.get("levels") or {}).items():
        if not isinstance(L, dict):
            continue
        ov = L.get("overall") or {}
        gain = {}
        for metric, b in (L.get("bootstrap_model_vs_gaussian") or {}).items():
            if isinstance(b, dict):
                gain[metric] = {"mean": _num(b.get("mean_gain")), "ci95": b.get("scene_ci95"),
                                "aoi_ci95": b.get("aoi_ci95"), "p_scene": _num(b.get("scene_p_gain_le_0")),
                                "p_aoi": _num(b.get("aoi_p_gain_le_0")), "n_scenes": b.get("n_scenes"),
                                "n_aois": b.get("n_aois"), "scenes_with_gain": b.get("scenes_with_gain")}
        ds = L.get("downstream") or {}
        dg = L.get("downstream_bootstrap_model_vs_gaussian") or {}
        levels[lv] = {
            "hidden": round(sum(hidden[lv]) / len(hidden[lv]), 4) if lv in hidden else None,
            "overall": {m: _pick(ov.get(m), FILL_METRICS) for m in ("model", "gaussian_fill", "mean_fill") if m in ov},
            "gain": gain,
            "downstream": {m: _num((v or {}).get("mIoU")) for m, v in ds.items() if isinstance(v, dict)},
            "downstream_iou": {m: (v or {}).get("iou") for m, v in ds.items() if isinstance(v, dict)},
            "downstream_gain": {"mean": _num(dg.get("gain")), "ci95": dg.get("scene_ci95"),
                                "p_le_0": _num(dg.get("p_gain_le_0"))} if dg else None,
            "by_class": {m: {c: _num((v or {}).get("psnr")) for c, v in (cls or {}).items()}
                         for m, cls in (L.get("by_class") or {}).items() if isinstance(cls, dict)},
            "by_aoi": {a: {m: _num((v or {}).get("psnr")) for m, v in (ms or {}).items()}
                       for a, ms in (L.get("by_aoi") or {}).items() if isinstance(ms, dict)},
        }
    return {"file": os.path.basename(path), "run": _stem(path, "eval_", "_val.json"), "ckpt": _ckpt_name(d.get("ckpt")),
            "split": d.get("split"), "n_scenes": d.get("n_scenes"), "config": _config(d.get("config")),
            "levels": levels}


def _row(key: str, r: Dict) -> Dict:
    pipe, _, clf = key.partition(" | ")
    hid, who = r.get("hidden") or {}, r.get("whole") or {}
    ci = hid.get("aoi_ci") or hid.get("scene_ci") or {}
    return {"key": key, "pipeline": r.get("pipeline", pipe.strip()), "classifier": r.get("family", clf.strip()),
            "hidden": _num(hid.get("mIoU_mean")), "hidden_std": _num(hid.get("mIoU_std")),
            "hidden_ci95": ci.get("mIoU") if isinstance(ci, dict) else None,
            "whole": _num(who.get("mIoU_mean")), "n": hid.get("n") or r.get("n_members"), "iou": hid.get("iou")}


def _contrast(name: str, c: Dict) -> Dict:
    scene, aoi = c.get("scene") or {}, c.get("aoi") or {}
    return {"name": name or c.get("name"),
            "diff": _num(c.get("diff", c.get("mean_diff"))),
            "ci95": c.get("ci95") or scene.get("ci"), "aoi_ci95": aoi.get("ci"),
            "p": _num(aoi.get("p", scene.get("p"))),  # two-sided bootstrap p (stats.compare_* records)
            "p_le_0": _num(c.get("p_le_0")),  # one-sided P(diff <= 0) (landcover_benchmark contrasts)
            "p_adj": _num(c.get("p_aoi_adj")),
            "verdict": c.get("verdict")}


def parse_benchmark(d: Dict, path: str, kind: str) -> Dict:
    prefix = "landcover_benchmark_" if kind == "landcover" else "classifier_benchmark_"
    raw = d.get("raw") or {}
    levels = {}
    for lv, L in (d.get("aggregate") or {}).items():
        if not isinstance(L, dict):
            continue
        rows = [_row(k, r) for k, r in (L.get("rows") or {}).items() if isinstance(r, dict)]
        cs = L.get("contrasts") or {}
        contrasts = ([_contrast(k, c) for k, c in cs.items() if isinstance(c, dict)] if isinstance(cs, dict)
                     else [_contrast(c.get("name", ""), c) for c in cs if isinstance(c, dict)])
        levels[lv] = {"rows": rows, "contrasts": contrasts, "ref": L.get("ref")}
    return {"file": os.path.basename(path), "name": _stem(path, prefix, "_val.json"), "kind": kind,
            "split": raw.get("split"), "fusion": [_ckpt_name(p) for p in raw.get("fusion") or []],
            "classifiers": [_ckpt_name(p) for p in raw.get("clf") or []],
            "n_scenes": len(raw.get("scenes") or []) or None, "levels": levels}


def parse_run(d: Dict, path: str) -> Optional[Dict]:
    metrics, where = (d.get("select"), "select") if isinstance(d.get("select"), dict) else (d.get("val"), "val")
    if not isinstance(metrics, dict):
        return None
    cfg = d.get("config") or {}
    sets = {k: _pick(v, FILL_METRICS) for k, v in metrics.items() if isinstance(v, dict)}
    if not sets and _num(metrics.get("psnr")) is not None:  # the network search saved one flat set: the model's own
        sets = {"trained_crcdnet": _pick(metrics, FILL_METRICS)}
    return {"file": os.path.basename(path), "name": d.get("name") or _stem(path), "config": _config(cfg),
            "protocol": cfg.get("protocol", "P1"), "params": d.get("params"), "seconds": d.get("seconds"),
            "best_iter": d.get("best_iter"), "final": d.get("final"), "metrics_on": where,
            "metrics": sets}


def parse_story(d: Dict, path: str) -> Dict:
    stories = []
    for aoi, s in (d.get("stories") or {}).items():
        if not isinstance(s, dict):
            continue
        stories.append({"aoi": aoi, "class": s.get("class"), "expected_sign": s.get("expected_sign"),
                        "held_out": s.get("held_out_for_this_model"), "first": s.get("first"), "last": s.get("last"),
                        "clf_delta": _num(s.get("clf_delta")), "dw_delta": _num(s.get("dw_delta")),
                        "pass": s.get("pass"), "dates": [{"date": x.get("date"), "clf": x.get("clf"), "dw": x.get("dw")}
                                                         for x in s.get("dates") or [] if isinstance(x, dict)]})
    return {"file": os.path.basename(path), "name": _stem(path, "story_"), "ckpt": _ckpt_name(d.get("ckpt")),
            "stories": stories}


# ================================================================ scrub + load
def scrub(o: Any, banned: set) -> Any:
    """Drop every dict key / list string / {"aoi": ...} item that names a test-split AOI (case-insensitive)."""
    if isinstance(o, dict):
        if isinstance(o.get("aoi"), str) and o["aoi"].lower() in banned:
            return None
        return {k: scrub(v, banned) for k, v in o.items() if not (isinstance(k, str) and k.lower() in banned)}
    if isinstance(o, list):
        out = []
        for v in o:
            if isinstance(v, str) and v.lower() in banned:
                continue
            v2 = scrub(v, banned)
            if v2 is None and isinstance(v, dict):
                continue
            out.append(v2)
        return out
    return o


def _files(cfg: WebConfig, pattern: str) -> List[str]:
    return sorted(p for p in glob.glob(os.path.join(cfg.logs_dir, pattern))
                  if os.path.isfile(p) and not p.endswith("_test.json"))


SOURCES = [
    ("fusion_eval", "eval_*_val.json", parse_fusion_eval),
    ("landcover", "landcover_benchmark_*_val.json", lambda d, p: parse_benchmark(d, p, "landcover")),
    ("classifier_benchmark", "classifier_benchmark_*_val.json", lambda d, p: parse_benchmark(d, p, "classifier")),
    ("training_runs", "p2_*.json", parse_run),
    ("training_runs", "e0*.json", parse_run),
    ("stories", "story_*.json", parse_story),
]
DECIDERS = ("promote1", "promote_loss", "promote2")


def _load(path: str, parser, errors: List[Dict]) -> Optional[Dict]:
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        if not isinstance(d, dict):
            raise ValueError("top level is not an object")
        return parser(d, path)
    except Exception as exc:  # one bad file must not hide the others
        errors.append({"file": os.path.relpath(path, os.path.dirname(path.rstrip(os.sep))).replace(os.sep, "/"),
                       "error": f"{type(exc).__name__}: {exc}"[:300]})
        return None


RESCORE_PREFIX = "E_"


def supersede_rescored(evals: List[Dict]) -> tuple:
    """Keep one entry per fusion run. Stage E rescored finished evals under new names (eval_E_<name>_val.json: the
    composite SSIM added and the downstream scores redone with the P2 classifier) and left the originals in place, so
    both files exist. Where E_<name> and <name> scored the same checkpoint on the same split, the rescored entry is
    kept (marked ``supersedes``) and the original is dropped. An E_ file without an original, or one that scored a
    different checkpoint, leaves both entries alone. Returns (kept, [{"file": original, "by": rescored}])."""
    by_run = {e.get("run"): e for e in evals}
    drop, replaced = set(), []
    for e in evals:
        run = e.get("run") or ""
        if not run.startswith(RESCORE_PREFIX):
            continue
        orig = by_run.get(run[len(RESCORE_PREFIX):])
        if orig is None or orig.get("ckpt") != e.get("ckpt") or orig.get("split") != e.get("split"):
            continue
        drop.add(id(orig))
        e["supersedes"] = orig.get("file")
        replaced.append({"file": orig.get("file"), "by": e.get("file")})
    return [e for e in evals if id(e) not in drop], replaced


def study(cfg: WebConfig) -> Dict:
    from backend.web import catalog as CAT
    from backend.web import compare as CMP
    from backend.web import robustness as RB

    splits = CAT.read_splits(cfg)
    return {"fusion": RB.WINNER, "classifier": CMP.STUDY_CLASSIFIER, "classifiers": dict(CMP.CLASSIFIER_NAMES),
            **{k: len(splits[k]) for k in ("train", "val", "test")}}


def collect(cfg: WebConfig, banned: set) -> Dict:
    out: Dict[str, Any] = {"fusion_eval": [], "landcover": [], "classifier_benchmark": [], "training_runs": [],
                           "stories": [], "stage_a": None, "errors": [], "missing": [], "superseded": [],
                           "robustness": None, "program_m": None, "multidate": None, "study": None, "levels": LEVELS, "disclaimer": DISCLAIMER}
    try:
        out["study"] = study(cfg)
    except Exception as exc:  # never takes the page down
        out["errors"].append({"file": "study", "error": f"{type(exc).__name__}: {exc}"[:300]})
    if not os.path.isdir(cfg.logs_dir):
        out["missing"].append("logs/ (no saved results yet)")
        return out
    for section, pattern, parser in SOURCES:
        for p in _files(cfg, pattern):
            r = _load(p, parser, out["errors"])
            if r is not None:
                out[section].append(r)
    out["fusion_eval"], out["superseded"] = supersede_rescored(out["fusion_eval"])
    for section, label in (("fusion_eval", "logs/eval_*_val.json"), ("landcover", "logs/landcover_benchmark_*_val.json"),
                           ("classifier_benchmark", "logs/classifier_benchmark_*_val.json"),
                           ("stories", "logs/story_*.json")):
        if not out[section]:
            out["missing"].append(label)
    sa_dir = os.path.join(cfg.logs_dir, "stageA")
    if os.path.isdir(sa_dir):
        runs, deciders = [], {}
        for p in sorted(glob.glob(os.path.join(sa_dir, "*.json"))):
            name = _stem(p)
            if name in DECIDERS:
                try:
                    with open(p, encoding="utf-8") as f:
                        deciders[name] = json.load(f)
                except Exception as exc:
                    out["errors"].append({"file": f"stageA/{os.path.basename(p)}", "error": f"{type(exc).__name__}: {exc}"})
                continue
            r = _load(p, parse_run, out["errors"])
            if r is not None:
                runs.append(r)
        out["stage_a"] = {"runs": runs, "deciders": deciders}
        if not runs:
            out["missing"].append("logs/stageA/*.json (no finished run yet)")
    else:
        out["missing"].append("logs/stageA/ (Stage A has not written results yet)")
    from backend.web import robustness as RB

    try:
        out["robustness"] = RB.collect(cfg)
    except Exception as exc:  # never takes the page down
        out["errors"].append({"file": "robustness", "error": f"{type(exc).__name__}: {exc}"[:300]})
    from backend.web import program_m as PM

    try:
        out["program_m"] = PM.collect(cfg)
    except Exception as exc:  # never takes the page down
        out["errors"].append({"file": "program_m", "error": f"{type(exc).__name__}: {exc}"[:300]})
    from backend.web import multidate as MDR

    try:
        out["multidate"] = MDR.collect(cfg)
    except Exception as exc:  # never takes the page down
        out["errors"].append({"file": "multidate", "error": f"{type(exc).__name__}: {exc}"[:300]})
    return scrub(jsonable(out), banned)


class ResultsCache:
    """Re-parses only when a file in logs/ (or logs/stageA/) changes."""

    def __init__(self):
        self._lock = threading.Lock()
        self._key = None
        self._val = None

    @staticmethod
    def _signature(cfg: WebConfig):
        from backend.web import multidate as MDR
        from backend.web import program_m as PM
        from backend.web import robustness as RB

        sig = []
        paths = [p for d in (cfg.logs_dir, os.path.join(cfg.logs_dir, "stageA"))
                 for p in sorted(glob.glob(os.path.join(d, "*.json")))] + RB.sources(cfg) + PM.sources(cfg) + MDR.sources(cfg)
        for p in paths:
            try:
                st = os.stat(p)
                sig.append((p, st.st_mtime, st.st_size))
            except OSError:
                pass
        return (cfg.logs_dir, tuple(sig))

    def get(self, cfg: WebConfig, banned: set) -> Dict:
        key = (self._signature(cfg), tuple(sorted(banned)))
        with self._lock:
            if key != self._key:
                self._val = collect(cfg, banned)
                self._key = key
            return self._val
