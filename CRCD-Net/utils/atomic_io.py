"""Atomic file replace that survives a transient lock on Windows.

The project lives inside OneDrive. While OneDrive (or an antivirus scanner) has a result file open for upload,
``os.replace(tmp, dst)`` fails with ``PermissionError: [WinError 5] Access is denied``. On 2026-11-25 this killed
Stage A config ``r0_d3_w48_mid_separate`` after it had finished training. The lock clears within seconds, so a
short retry with backoff is enough.
"""
from __future__ import annotations

import os
import time


def replace_with_retry(src: str, dst: str, tries: int = 8, delay: float = 0.25, sleep=time.sleep) -> None:
    """os.replace(src, dst), retrying on PermissionError with exponential backoff (about 1 min in total).

    Re-raises the last error if every attempt fails, so a persistent problem still surfaces as a failed job.
    """
    for k in range(tries):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if k == tries - 1:
                raise
            sleep(delay * (2 ** k))
