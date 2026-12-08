# Environment (the machine the research program ran on)

Recorded 2026-11-24 from the interpreter that runs `program/run_jobs.py` (`python` on PATH).
Exact package versions are in [`requirements-lock.txt`](../requirements-lock.txt). Regenerate them with `python -I tools/make_requirements_lock.py`.

| item | value |
|---|---|
| OS | Windows 11 Pro, build 10.0.26300 (AMD64) |
| CPU | Intel Core Ultra 9 185H: 16 cores / 22 logical processors, no GPU used |
| RAM | 31.5 GB |
| Python | 3.14.6 (CPython, MSC v.1944, 64-bit) at `C:\Users\pragd\AppData\Local\Python\pythoncore-3.14-64\python.exe` |
| pip | 26.2.1 |
| torch | **2.14.1+cpu**: CUDA none, git `5c48869`, BLAS = MKL, MKL-DNN v3.12.0, OpenMP, CPU capability AVX2, 16 intra-op / 16 inter-op threads by default |
| numpy | 2.5.2 |
| rasterio / GDAL / PROJ | 1.5.1 / 3.12.4 / 9.8.1. GDAL is the copy bundled in the rasterio wheel; no system GDAL is needed. |
| earthengine-api / geemap | 1.7.40 / 0.38.3 (only for the GEE export) |
| streamlit / Flask | 1.62.0 / 3.1.3 (dashboard and API only) |

## Install
```
python -m pip install -r requirements-lock.txt
```
The lock contains an `--extra-index-url https://download.pytorch.org/whl/cpu` line, so `torch==2.14.1+cpu` resolves to the CPU wheel.

Platform-only packages carry markers, for example `colorama ; platform_system == "Windows"`.

On another OS, a few pins may need their nearest available version. The pins that matter for the numbers are torch, numpy, scipy, scikit-image and rasterio.

## How the lock is made (`tools/make_requirements_lock.py`)
1. Every project `.py` file is parsed with `ast`. Nothing is imported, and data/, logs/, outputs/ and figures/ are skipped.
2. The third-party top-level imports it finds are:
   - numpy, scipy, scikit-image, torch;
   - rasterio, earthengine-api (`ee`), geemap;
   - streamlit, streamlit-folium, folium, pyproj, pandas, pillow, matplotlib;
   - Flask, Werkzeug;
   - pytest.
3. These 17 distributions, plus the 109 that they require (an environment-marker-aware closure), are pinned to the `pip freeze` versions.
4. Nothing else in this interpreter is listed, for example onnxruntime, statsmodels or python-pptx.

## Reproducibility notes
- **CPU float results:** they can differ in the last bits with the thread count, the MKL version and the CPU instruction set (AVX2 here).
  - On this machine, the same code and seed gave **bit-identical** results across runs; see `docs/program_status.md`, the 23 Nov duplicate queue.
  - On another machine, expect agreement to about 1e-5, not bit equality.
- **Thread count:** the trainers take `--threads`. By default torch uses 16 threads here. Set `OMP_NUM_THREADS` / `--threads` to compare timings.
- **Python 3.14 is recent.** `environment.yml` still says 3.11, and that environment was never used for the research program. See the proposed diff below.
- **GEE re-export:** Earth Engine collections are reprocessed over time, so a fresh export of the same AOI and date is **not guaranteed to be identical**. Keep the exported `data/` as the frozen input of record; see `docs/reproduce.md`, step 0.

## Proposed changes (not applied; `requirements.txt` and `environment.yml` are untouched)

`requirements.txt` serves the Streamlit Cloud deploy, which deliberately leaves out torch. Keep that role. Two pins are never imported anywhere in the project, and Werkzeug is now imported directly by `backend/api/web_routes.py`:

```diff
 # --- Core numerical / imaging stack ---
 numpy==2.5.2
 pandas==3.0.5
 matplotlib==3.11.1
-scikit-learn==1.9.0
 scikit-image==0.26.0
 scipy==1.18.1
 Pillow==12.3.0

 # --- Backend API (app.py / backend/) -- not used by the Streamlit deploy,
 # kept so the Flask service in this repo still installs from the same file.
 Flask==3.1.3
-python-dotenv==1.2.3
+Werkzeug==3.1.8          # imported directly by backend/api/web_routes.py (Flask pins it anyway)
 requests==2.34.2
+
+# The research program (training / evaluation, torch CPU) installs from requirements-lock.txt instead.
```

(`requests` is not imported directly either, but earthengine-api and the Google client libraries need it. It is harmless to keep pinned.)

`environment.yml` lists a Python version and package set that the program never used. Proposal: make it a thin wrapper around the lock.

```diff
 name: crcd-net
 channels:
   - conda-forge
 dependencies:
-  - python=3.11
-  - flask
-  - numpy
-  - pandas
-  - scikit-learn
-  - matplotlib
+  - python=3.14
   - pip
   - pip:
-      - python-dotenv
-      - requests
+      - -r requirements-lock.txt
```
