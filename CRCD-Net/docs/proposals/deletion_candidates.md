# Deletion candidates: proposal only, nothing has been deleted or moved

Checked on 2026-11-23. Paths are relative to `OneDrive/Desktop/SEM 3/IDP/`. Each entry needs the user's OK.

| path | git state | evidence | proposal |
|---|---|---|---|
| `System_Architecture.docx` | tracked, **deleted in the working tree** (`git status`: ` D`) | not lost: a byte-identical copy is at `Docs/System_Architecture.docx` (same git blob `b8de89b4…`) | record the move with `git rm --cached "System_Architecture.docx"` (or keep Docs/ outside git, see `repo_root_migration.md`) |
| `literature_survey.docx` | tracked, **deleted in the working tree** | byte-identical copy at `Docs/literature_survey.docx` (blob `37651d4b…`) | same as above |
| `sentinel_fusion_preprocessing.py` | tracked (commit `2e24d98d`, Aug 2026) | an interactive `# %%` notebook-style GEE script (draw the AOI by hand, then run cell by cell). Superseded by `CRCD-Net/gee_data_collection.py` + `pull_training_aois.py` + `validate_export.py`, which are scripted, validated, and follow `DATA_CONTRACT.md`. No file in IDP references it | delete, or move to `Archives/` (its history stays in git) |
| `sentinel_fusion_preprocessing.js` | tracked (commit `2e24d98d`) | GEE Code Editor version of the same preprocessing (adds indices). Superseded the same way; not referenced anywhere | delete, or move to `Archives/` |

Also noticed (untracked, **not** investigated in depth; listed only so someone decides):
- `dashboard (2).py`, `backend_extracted/`, `dashboard_extracted/`, `change_detection/` at the IDP level look
  like older extracted copies of code that now lives in `CRCD-Net/`. Diff them before deciding.
- `Archives/added_func.zip`: unknown contents.
- `CRCD-Net/fusion/weights/crcdnet_maskrec_v1_no_context.pt` (tracked): an old input layout that
  `fusion.eval_fusion.load_fusion_model` refuses (`opt_in_ch` mismatch). It's a candidate to untrack once
  nothing cites it.

## Added on 2026-12-29, after sorting the CRCD-Net folder

Paths are relative to `CRCD-Net/`. Again nothing has been deleted.

| path | size | what it is | proposal |
|---|---|---|---|
| `docs/report.pdf` | 23 bytes | placeholder text written by the first scaffold (`create_structure.py` at the root of the GitHub branch), not a PDF. Nothing links to it. The scaffold's `architecture.png`, `workflow.png` and `ui_design.png` were the same and are real pictures now | delete, or replace with the final report |
| `assets/images/` | 2.3 MB, 12 pictures | outputs of the August provenance engine for one site (inputs, blends, weights, land cover, priority). No file refers to them | keep if the report needs them, else delete |
| `logs/stageA/r0_d3_w48_mid_separate.json.tmp` | 1 kB, tracked | the same content as the finished log beside it, left when a write on 25 Nov was interrupted before its rename | delete |
| `fusion/weights/crcdnet_maskrec_v1_no_context.pt` | tracked | first weights, in an input layout the loader refuses | untrack |
| `fusion/weights/postP5/*.stopped_*.pt` | 4 files, 1.07 GB | copies set aside when a training run was stopped and started again; the finished weights lie beside them | delete once nobody wants to look into the stopped runs |
| `web_cache/` | 595 MB | results the web app saved, about two thirds of them from older versions of the code, which it no longer reads | safe to empty at any time; it fills again |
| `outputs/` | 12 MB | exports of the August dashboard and `dj_Final_Review.pptx` | keep the slides, look through the rest |
