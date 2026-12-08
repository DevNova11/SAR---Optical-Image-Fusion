# Stage F reproducibility notes (2026-11-24)

1. **`run_all.py`** is the single entry point.
   - Steps: checks (validate_export + DW grid, train/val only) → `plan_initial.py` → `stage_a/b/c.py plan` → `stage_d.py plan` (after Stage A) → `program/run_jobs.py` until the next barrier → `make_figures.py`.
   - Flags: `--keep-going` replans and continues after each barrier; `--status` summarises the queue.
2. **`--dry-run`** runs nothing and writes nothing. It lists every queued, planned (planners rehearsed on a scratch copy of `jobs.jsonl`; the real file's md5 is checked unchanged) and projected (Stage A rungs, Stage C `C_queue` output) job, each with estimated CPU hours. It also accepts `--stage`, `--brief` and `--json`.
3. **Estimate as of 24 Nov:** ~150 CPU h left (~6.3 days): A ~67, C ~38, D ~22, B ~21, P2 ~2. Sources, in order of preference: measured, planner (`stage_c` / `stage_d` / `stage_a.projected_hours`), similar finished jobs, `DEFAULT_HOURS`.
4. **Phase 5 guard:** `--stage P5` is refused without `--phase5-confirmed` (exit 3). Any runner segment holding a test job (stage P5, `--split test`, `--phase5-confirmed`, `--allow-test`) is refused too. Phase 5 jobs come from a ```phase5-jobs block in `docs/final_protocol.md` (a proposed contract).
5. **Tests:** `tests/test_run_all.py` has 11 tests and runs in ~1–3 s. They use temporary queue and status files, patch every execution path to fail, assert the real queue is unchanged, and import no torch.
6. **`requirements-lock.txt`:** 17 directly imported distributions + 109 required ones, pinned from `pip freeze` with a torch CPU index line. Regenerate with `python -I tools/make_requirements_lock.py`. `docs/environment.md` has the machine (Core Ultra 9 185H, Python 3.14.6, torch 2.14.1+cpu with MKL/AVX2, GDAL 3.12.4) and proposed diffs for `requirements.txt` and `environment.yml`, which are untouched.
7. **Cards and guide:** `docs/MODEL_CARD.md` and `docs/DATA_CARD.md` leave every result number as TODO. `docs/reproduce.md` covers GEE export → checks → program → stats → figures → Phase 5, plus resuming after a reboot.
8. **Spatial leak (verified, headers and names only, no test file opened):** train `custom_25p2900_55p3400` lies 91 % inside val `dubai_islands_v2`, and `custom_25p3333_55p2681` 6 %. Test `custom_25p2986_55p3123` has Dubai's centre and lies 100 % inside it (different dates). Train `custom_11p0100_76p9505` and `custom_11p0104_76p9499` are 94 % the same footprint.
9. **Other findings:**
   - Train scene `custom_11p0104_76p6499` 2021-08-20 is 89 % nodata, over validate_export's 60 % gate. `run_all` reports it as a warning; `--strict-nodata` makes it an error.
   - `p2_crcdnet_s0` logged 15.4 h against a 6 h timeout (laptop sleep or contention). It is marked `measured*` and excluded from estimates.
   - `semantics/train_classifier.py --split test` lacks its own `--phase5-confirmed` guard.
10. **Gaps / follow-ups:**
    - No script re-exports all 38 AOIs: an AOI registry (geometry + dates) is needed.
    - The test AOIs' overlap check needs their header bounds at Phase 5 sign-off.
    - `docs/final_protocol.md` should adopt the ```phase5-jobs block.
    - `fusion/eval_fusion.py` has no test split.

**Update 2026-11-27 (Stage F, main session):**
- `docs/final_protocol.md` now exists and has the ```phase5-jobs block: 14 jobs, ~3.8 h. Its frozen inputs are fingerprinted in `docs/final_protocol.sha256`. `tests/test_final_protocol.py` checks the block parses and every job is a guarded test job writing to `results/`.
- `fusion/eval_fusion.py` now has `--split test`, behind `--phase5-confirmed`, writing to `results/` (tests in `tests/test_eval_fixes.py`).
- Item 9: `semantics/train_classifier.py --split test` does have its own guard (`--phase5-confirmed`, checked before loading).
- `requirements-lock.txt` was re-checked against `pip freeze` with `tools/make_requirements_lock.py --check`: every pin is unchanged.
