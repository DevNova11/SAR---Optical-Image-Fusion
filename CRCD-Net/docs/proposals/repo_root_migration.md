# Proposal: move the git root from the home folder to CRCD-Net

Status: **proposal only.** Nothing here has been run. Do it after the CPU program finishes, or during a
planned pause: the runner reads files from this folder, and the main session commits here.

## Why

The repository's root is `C:\Users\pragd` (the whole home folder). Measured on 2026-11-23:

| fact | value |
|---|---|
| commits (all branches) | 8 |
| branches | `master`, `ml-change-detection`, `helper/dashboard-docs` |
| remote | **none** (`git remote -v` is empty), so no one else has a clone to break |
| tracked files | 10,124, of which 9,660 under `.ai-navigator/` (a micromamba env), 337 under `.affinity/`, 2 EasyOCR model files |
| object pack size | **5.10 GiB** (almost all from the commit `73aefeac "1st Draft"`, which committed the tool folders) |
| CRCD-Net tracked files | 124 under `OneDrive/Desktop/SEM 3/IDP/` (code, 18 demo-data files, 3 `.pt` weights, `docs/report.pdf`) |
| other projects in history | `0cac406d "Completed PRD"` adds a gitlink `OneDrive/Desktop/AI-StudyPlanner/AI--Study-Planner` |
| risk seen | an untracked `.ai-navigator/.../etc/aau_token` sits under the root; one `git add -A` would commit it |

Problems this causes:
- every `git status` scans the whole home folder;
- a careless `git add -A` can commit secrets or gigabytes;
- the repo can't be pushed to GitHub as is (size, and private files);
- teammates can't clone just the project.

## History per commit (what survives a filter to CRCD-Net)

| commit | message | touches | after `--subdirectory-filter CRCD-Net` |
|---|---|---|---|
| `0cac406d` | Completed PRD | AI-StudyPlanner gitlink | dropped (empty) |
| `73aefeac` | 1st Draft | `.ai-navigator`, `.affinity`, `.EasyOCR` | dropped (empty) |
| `2e24d98d` | Add Sentinel-1/Sentinel-2 fusion preprocessing pipeline | `IDP/sentinel_fusion_preprocessing.{py,js}` | dropped (outside CRCD-Net); kept if the root is IDP |
| `8678c284` | Add Person A data acquisition & preprocessing | CRCD-Net (+ IDP docx) | kept (rewritten SHA) |
| `0db34dd6` | Add CRCD-Net ML: classifier, fusion, ... | CRCD-Net | kept |
| `58e55dbf`, `0d0d2824`, `0c23e457` | helper branch (stats, dashboard, make_figures) | CRCD-Net | kept |
| later commits by the main session | | CRCD-Net | kept |

Every SHA changes. `git filter-repo` writes `.git/filter-repo/commit-map` (old → new), so keep it next to
`docs/` if any document quotes an old SHA (for example `docs/notes/helper_notes.md`).

## Options

**A. Filtered history at `CRCD-Net/` (recommended).** Keeps the real project history (8678c284 onwards) and all
three branches. The result is a small repo containing only project files. A history rewrite is safe here
because there is no remote and no other clone.

**A'. Same, rooted at `IDP/`.** Also keeps `sentinel_fusion_preprocessing.*`, the course `Docs/`, and
`Research Papers/`. Not recommended: the research PDFs are third-party copyrighted files, the .pptx/.docx files
are large binaries, and those can live outside git (OneDrive already syncs them).

**B. Fresh repo, no history.** `git init` in CRCD-Net and one import commit, keeping the old home `.git` as a
read-only archive for history. It's the simplest, but it loses `git blame` and the branch structure.

**C. Keep the home root, add the interim whitelist `.gitignore`** (`gitignore.proposed`, part B) and
`git rm -r --cached .ai-navigator .affinity .EasyOCR`. This stops new accidents but keeps the 5 GiB of
history and the home-folder scans. Only a stopgap.

## Plan for option A (run by the user, or by a session with explicit approval)

0. **Preconditions.**
   - The program is stopped or idle: `program/.runner.lock` is absent, and no `python` job is running.
   - The main session has committed what it wants on its branch.
   - There is a backup copy of `C:\Users\pragd\.git` (or a full OneDrive/disk backup).
1. **Install** `git-filter-repo` (`pip install git-filter-repo`).
2. **Make a working clone.** The 5 GiB pack is copied once and the original is never touched:
   ```
   git clone --no-local --mirror C:\Users\pragd D:\migrate\crcd.git
   cd D:\migrate\crcd.git
   git filter-repo --subdirectory-filter "OneDrive/Desktop/SEM 3/IDP/CRCD-Net"
   ```
3. **Verify the filtered repo:**
   - `git log --all --oneline --graph` shows the expected commits and all three branches;
   - `git count-objects -vH` shows a size in MB, not GB;
   - `git ls-tree -r --name-only ml-change-detection` lists only project files: no `.ai-navigator`, no
     `aau_token`, no docx.
4. **Optional cleanups in the clone**, before the first push:
   - add `.gitignore` from `gitignore.proposed`, part A;
   - `git lfs migrate import --include="*.pt,*.tif"` if weights and demo scenes should go to Git LFS. This is
     a second rewrite, so decide before pushing.
5. **Attach it to the working folder without touching any working file.**
   - Copy the filtered repo in as `CRCD-Net\.git`: `git clone D:\migrate\crcd.git tmp`, then move `tmp\.git`
     to `CRCD-Net\.git`.
   - In CRCD-Net, point HEAD at the branch that matches the files on disk:
     `git symbolic-ref HEAD refs/heads/<branch>`.
   - Rebuild only the index: `git read-tree HEAD`. This does not write any working-tree file.
   - `git status` should now show the same uncommitted changes as before, relative to the new root.
6. **Retire the home repo.**
   - Rename `C:\Users\pragd\.git` to `C:\Users\pragd\.git-home-archive` (or move it to external storage).
   - Until this is done, the outer repo sees `CRCD-Net` as an embedded repository and its tracked files under
     that path as changed. Do not commit in the outer repo after step 5.
7. **Push** (optional): create a private GitHub repo and `git push -u origin --all`.
8. **Fix references:**
   - update any old SHAs quoted in docs, using `commit-map`;
   - tell the main session and the team the new root path. The program's paths are relative to CRCD-Net, so
     the runner needs no change.

**Rollback:** until step 6 nothing is lost. Delete `CRCD-Net\.git` and the home repo is exactly as before.

## What happens to the branches

| branch | now (home root) | after A |
|---|---|---|
| `master` | `8678c284` | rewritten `8678c284'` (Person A pipeline) |
| `ml-change-detection` | `0db34dd6` + main session's future commits | rewritten, same commits |
| `helper/dashboard-docs` | `0db34dd6` + 3 helper commits (+ any later ones) | rewritten. Merge into `ml-change-detection` before or after; the order doesn't matter, but do it once |

The `AI-StudyPlanner` gitlink and the tool folders disappear from the new repo's history. They remain in the
archived home `.git` if ever needed.
