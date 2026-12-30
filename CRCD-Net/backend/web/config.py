"""Paths and limits for the web API. Read once per request from ``current_app.config["CRCD_WEB"]`` when set (tests
point everything at a temp dir), else from the environment.

    CRCD_DASHBOARD_DATA_DIR   scene GeoTIFFs (default <root>/data; same variable as the Streamlit dashboard)
    CRCD_WEB_CACHE            rendered PNGs and comparison / change results (default <root>/web_cache)
    CRCD_WEB_THREADS          torch threads for on-demand inference (default: half of the processor, 2 to 8; see own_threads)
    CRCD_WEB_LIVE_DIR         live areas pulled from Earth Engine (default <data dir>/live; never the study's data/)
    CRCD_WEB_REAL_DIR         real cloudy/clear pairs (default <data dir>/real_clouds; train/val sites only)
    CRCD_FUSION_CKPT / CRCD_CLASSIFIER_CKPT   default checkpoints (handled by dashboard/methods.py)
"""
from __future__ import annotations

import os
from dataclasses import dataclass, replace
from typing import Optional

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@dataclass(frozen=True)
class WebConfig:
    root: str
    data_dir: str
    cache_dir: str
    logs_dir: str
    splits_path: str
    threads: int = 2
    live_dir: str = ""
    real_dir: str = ""

    @property
    def live(self) -> str:
        """Where live areas (pulled from Earth Engine on request) are saved: apart from the study's frozen data/."""
        return self.live_dir or os.path.join(self.data_dir, "live")

    @property
    def real(self) -> str:
        """Real cloudy/clear pairs exported by data_tools/real_cloud_export.py (train/val sites only, untracked)."""
        return self.real_dir or os.path.join(self.data_dir, "real_clouds")

    @property
    def live_real(self) -> str:
        """Real cloudy/clear pairs of live areas (added 2026-12-21): inside the live folder, so its ignore-everything
        .gitignore covers them, and apart from the study's pairs."""
        return os.path.join(self.live, "real_clouds")

    def with_(self, **kw) -> "WebConfig":
        return replace(self, **kw)


def _int(v, default: int) -> int:
    try:
        return max(1, int(v))
    except (TypeError, ValueError):
        return default


def own_threads(cores: Optional[int] = None) -> int:
    """Threads for a run nobody set a number for: half of the processor, so that the rest of the computer stays usable,
    and no more than 8, where the networks stop gaining. The maps do not depend on the number."""
    return max(2, min(8, (cores or os.cpu_count() or 4) // 2))


def from_env(root: str = PROJECT_ROOT, env=None) -> WebConfig:
    env = os.environ if env is None else env
    return WebConfig(
        root=root,
        data_dir=env.get("CRCD_DASHBOARD_DATA_DIR") or os.path.join(root, "data"),
        cache_dir=env.get("CRCD_WEB_CACHE") or os.path.join(root, "web_cache"),
        logs_dir=os.path.join(root, "logs"),
        splits_path=os.path.join(root, "evaluation", "splits.json"),
        threads=_int(env.get("CRCD_WEB_THREADS"), own_threads()),
        live_dir=env.get("CRCD_WEB_LIVE_DIR") or "",
        real_dir=env.get("CRCD_WEB_REAL_DIR") or "",
    )
