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
