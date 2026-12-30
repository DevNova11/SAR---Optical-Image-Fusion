"""Back end of the CRCD-Net web app (``web/``, Vite + React). Served by the Flask blueprint in
``backend/api/web_routes.py``.

    config.py   where data, logs, splits and the on-disk cache live (env vars, overridable in tests)
    catalog.py  the AOI catalogue and the test-split guard (test AOIs are never listed or served)
    render.py   numpy -> PNG for the map layers and the comparison / change panels
    compare.py  the three gap-filling methods side by side (reuses dashboard/methods.py), cached on disk
    change.py   two-date land-cover change (Dynamic World labels or the trained classifier), cached on disk
    results.py  normalised read of the saved evaluation JSON in logs/ (degrades when files are missing)

Nothing here trains or evaluates anything dataset-wide; a comparison or change view runs inference on ONE scene
on demand, with torch limited to half of the processor and at most 8 threads (CRCD_WEB_THREADS sets another number).
"""
