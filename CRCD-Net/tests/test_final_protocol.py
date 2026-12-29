"""docs/final_protocol.md stays consistent with the code: its Phase 5 job block parses with run_all.phase5_jobs, every
job targets the test split only behind --phase5-confirmed and writes to results/, and every frozen input it names is
fingerprinted in docs/final_protocol.sha256 (small files are re-hashed here; checkpoints only checked for presence).
Nothing here loads data or a model."""
import hashlib
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import run_all as R  # noqa: E402

SHA = os.path.join(ROOT, "docs", "final_protocol.sha256")


def _jobs():
    jobs, why = R.phase5_jobs(os.path.join(ROOT, "docs", "final_protocol.md"))
    assert jobs, why
    return jobs


def _frozen():
    with open(SHA, encoding="utf-8") as f:
        return {p: h for h, p in (line.split() for line in f if line.strip())}


def test_phase5_block_parses_and_every_job_is_a_guarded_test_job_writing_to_results():
    jobs = _jobs()
    ids = [j["id"] for j in jobs]
    assert len(ids) == len(set(ids)) == 14
    for j in jobs:
        cmd = [str(c) for c in j["cmd"]]
        assert j["stage"] == "P5" and j["id"].startswith("P5_")
        assert "--phase5-confirmed" in cmd
        assert cmd[cmd.index("--split") + 1] == "test"
        assert j["done"].startswith("results/"), j["id"]
        if "--out-dir" in cmd:
            assert cmd[cmd.index("--out-dir") + 1].startswith("results")
        script = next(c for c in cmd if c.endswith(".py"))
        assert os.path.exists(os.path.join(ROOT, script)), script
        assert R.is_phase5(j), f"{j['id']}: run_all would not treat it as a Phase 5 job"


def test_every_frozen_input_of_the_phase5_jobs_is_fingerprinted():
    frozen = _frozen()
    for j in _jobs():
        for c in j["cmd"]:
            c = str(c)
            if c.endswith((".pt", ".json")) and c.startswith(("fusion/", "semantics/", "logs/")):
                assert c in frozen, f"{j['id']}: {c} is not in docs/final_protocol.sha256"
    assert "evaluation/splits.json" in frozen and "evaluation/fusion_selection.json" in frozen


def test_small_frozen_files_still_match_their_fingerprints():
    """The split definition, the selection slice and the change thresholds must not change after the freeze."""
    small = {p: h for p, h in _frozen().items() if p.endswith(".json")}
    assert small
    for p, h in small.items():
        path = os.path.join(ROOT, p)
        if not os.path.exists(path):
            pytest.skip(f"{p} is not in this checkout")
        with open(path, "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == h, f"{p} changed after the protocol was frozen"


# Changed after the test run, one optional flag each for post-hoc validation runs (docs/claims.md, section P)
CHANGED_SINCE = {"fusion/eval_fusion.py": "--out-dir", "evaluation/stats.py": "--downstream"}


def test_frozen_scripts_match_or_their_change_is_on_record():
    """Checked in either line ending, because a checkout may convert them."""
    with open(os.path.join(ROOT, "docs", "claims.md"), encoding="utf-8") as f:
        claims = f.read()
    scripts = {p: h for p, h in _frozen().items() if p.endswith(".py")}
    assert set(CHANGED_SINCE) < set(scripts)
    for p, h in scripts.items():
        with open(os.path.join(ROOT, p), "rb") as f:
            lf = f.read().replace(b"\r\n", b"\n")
        same = h in {hashlib.sha256(b).hexdigest() for b in (lf, lf.replace(b"\n", b"\r\n"))}
        if p in CHANGED_SINCE:
            assert not same and p in claims and CHANGED_SINCE[p] in claims, f"{p}: its change is not on record"
            assert not any(CHANGED_SINCE[p] in map(str, j["cmd"]) for j in _jobs() if p in map(str, j["cmd"]))
        else:
            assert same, f"{p} changed after the protocol was frozen"
