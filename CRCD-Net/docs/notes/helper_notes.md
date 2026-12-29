# Helper session notes (branch `helper/dashboard-docs`, 2026-11-23)

1. **Stats** (`evaluation/stats.py`): pure numpy, fixed seed. Paired scene- and AOI-cluster bootstrap for scalar metrics and confusion-matrix metrics (mIoU, per-class IoU); percentile-inversion two-sided p-values; Holm (and BH); effect sizes (mean diff, d_z, fraction of AOIs improved); exact AOI sign-flip test. Adapters read `eval_*` / `landcover_benchmark_*` and reproduce the logged gains and contrasts exactly. CLI: `python -I evaluation/stats.py <json> [--per-class] [--vs B.json] [--json-out f]`. Load it by path (importlib) if you want to skip `evaluation/__init__` (about 6 s).
2. **"Real vs noise" rule** (`stats.RULE`): **real** = Holm-adjusted AOI-cluster p < 0.05, plus |diff| ≥ MID, plus the same sign in ≥ 2/3 of AOIs. Per-class claims need the class in ≥ 3 AOIs (≥ 500 px each), else **insufficient** (val Bare Land is). Otherwise **negligible**, **suggestive** or **noise**. The **MIDs are my proposal and need your sign-off**: PSNR 0.10 dB, SSIM 0.005, RMSE 0.001, SAM 0.25°, mIoU/IoU 0.01. With 6 AOIs the sign-flip p can't go below 0.031.
3. **Dashboard**: new page `dashboard/pages/4_Method_Comparison.py`, with its back end in `dashboard/methods.py`. It shows the Gaussian fill, the fusion fill and the no-fill cloud-aware classifier side by side on a synthetic cloud. Test-split AOIs are refused. The stubs `charts.py`, `download.py`, `leaflet_map.py` and `utils/visualization.py` are implemented, and Home links to the page.
4. **Checkpoints**: set on the page or with `CRCD_FUSION_CKPT` / `CRCD_CLASSIFIER_CKPT`. Defaults: `fusion/weights/stageA/r2_*` > `exp/p2_crcdnet_s*` > other `p2_*` > `e01_crcdnet_v2`; classifier `exp/c01_p2_saropt_s*` > `classifier_dw.pt`. A missing or unusable file disables only that method; with no trained classifier, the fills use the rule-based classifier.
5. **Figures**: `make_figures.py` builds 26 figures, each with a CSV, from the current `logs/` (it picks up new `eval_*` files on its own; Stage A and the classifier benchmark are skipped until they exist), and refuses test-split files. `figures/` is generated, provisional and **not committed**.
6. **Tests**: `tests/test_stats.py` (34; the count grows with each eval file in `logs/`), `tests/test_dashboard.py` (24, including an end-to-end AppTest on a synthetic GeoTIFF scene), `tests/test_make_figures.py` (10). 68 pass. The only model runs were existing checkpoints on a 64×64 random array.
7. **Paper** (`paper/`): `related_work.md`, `methods.md` (written from the code), `limitations.md`, and `references.md`, with 27 references verified by web search and a separate ⚠ list of unverified ones. All result numbers are TODO.
8. **README**: rewritten from the actual tree and entry points, keeping the weak-label framing.
9. **Proposals** (`docs/proposals/`, nothing deleted or moved): `gitignore.proposed`, `repo_root_migration.md`, `model_card_template.md`, `deletion_candidates.md`. Findings:
   - the home repo has a 5.1 GiB pack, from `.ai-navigator`, `.affinity` and `.EasyOCR` committed in "1st Draft";
   - there is no remote;
   - an untracked `aau_token` file sits under the git root;
   - the two "deleted" .docx files are byte-identical copies now in `IDP/Docs/`.
10. **Not done or open**:
    - Stage E tables: use `stats.analyze_*` on the P2 files;
    - a format-specific handler for `classifier_benchmark_*` once its format exists;
    - merging this branch;
    - committing the final figures.
