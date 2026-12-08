"""Write requirements-lock.txt: `python -I -m pip freeze` of THIS interpreter, filtered to what CRCD-Net imports.

    python -I tools/make_requirements_lock.py            # -> requirements-lock.txt (project root)
    python -I tools/make_requirements_lock.py --check    # print the lock; write nothing

1. Third-party top-level imports are found with `ast` in every project .py file (data/, logs/, outputs/, figures/
   and caches are skipped). Nothing is imported, so torch is never loaded.
2. Each is mapped to its installed distribution (importlib.metadata.packages_distributions).
3. The closure of their declared requirements is added (extras ignored; environment markers evaluated here, and a
   platform marker is kept in the lock, e.g. pywin32 ; sys_platform == "win32").
4. Versions come from `pip freeze`, so the lock is exactly what this interpreter has installed.
requirements.txt and environment.yml are not touched (see docs/environment.md for the proposed changes).
"""
from __future__ import annotations

import argparse
import ast
import datetime
import importlib.metadata as md
import os
import platform
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".git", "data", "logs", "outputs", "figures", ".venv", "node_modules"}
SKIP_FILES = {"tools/make_requirements_lock.py"}  # this generator (its optional packaging import is not a project need)
TORCH_INDEX = "https://download.pytorch.org/whl/cpu"


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def scan_imports(root: str = ROOT):
    """{top-level module: [files]} for non-stdlib, non-local imports."""
    found, local = {}, set()
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        local.update(dns)
        for fn in fns:
            if not fn.endswith(".py"):
                continue
            local.add(fn[:-3])
            path = os.path.join(dp, fn)
            if os.path.relpath(path, root).replace("\\", "/") in SKIP_FILES:
                continue
            try:
                with open(path, encoding="utf-8") as f:
                    tree = ast.parse(f.read())
            except (SyntaxError, UnicodeDecodeError):
                continue
            for n in ast.walk(tree):
                names = [a.name for a in n.names] if isinstance(n, ast.Import) else \
                    [n.module] if isinstance(n, ast.ImportFrom) and n.level == 0 and n.module else []
                for m in names:
                    found.setdefault(m.split(".")[0], set()).add(os.path.relpath(path, root).replace("\\", "/"))
    local.add("data")  # data/ is a package (skipped above only to avoid scanning GeoTIFF folders)
    std = set(sys.stdlib_module_names)
    return {m: sorted(f) for m, f in found.items() if m not in std and m not in local}


def _requires(dist: str):
    """[(name, marker text or '')] of dist's requirements that apply here, extras excluded."""
    try:
        from packaging.requirements import Requirement
    except ImportError:  # packaging missing: keep every non-extra requirement
        Requirement = None
    out = []
    for r in md.requires(dist) or []:
        if Requirement is None:
            if "extra ==" in r:
                continue
            out.append((re.split(r"[ ;<>=!~\[(]", r, 1)[0], ""))
            continue
        req = Requirement(r)
        marker = str(req.marker) if req.marker else ""
        if req.marker and not req.marker.evaluate({"extra": ""}):
            continue
        out.append((req.name, marker if re.search(r"platform|sys_platform|os_name", marker) else ""))
    return out


def closure(direct):
    """{normalised dist name: platform marker or ''} for the direct dists and everything they require."""
    seen, todo = {}, [(d, "") for d in direct]
    while todo:
        name, marker = todo.pop()
        key = _norm(name)
        if key in seen:
            if not marker:
                seen[key] = ""  # reachable without a platform condition
            continue
        try:
            md.version(name)
        except md.PackageNotFoundError:
            continue  # not installed here (e.g. a marker for another OS)
        seen[key] = marker
        todo += [(n, m or marker) for n, m in _requires(name)]
    return seen


def freeze():
    out = subprocess.run([sys.executable, "-I", "-m", "pip", "freeze"], capture_output=True, text=True, check=True).stdout
    pins = {}
    for line in out.splitlines():
        if "==" in line and not line.startswith("#"):
            name, ver = line.split("==", 1)
            pins[_norm(name)] = (name, ver.strip())
    return pins


def build():
    imports = scan_imports()
    m2d = md.packages_distributions()
    direct, unmapped = {}, []
    for mod, files in sorted(imports.items()):
        dists = m2d.get(mod)
        if not dists:
            unmapped.append(mod)
            continue
        for d in dists:
            direct.setdefault(_norm(d), (d, mod, files))
    full = closure([d for d, _, _ in direct.values()])
    pins = freeze()
    lines = [
        "# requirements-lock.txt: exact versions of what CRCD-Net imports, plus their requirements.",
        f"# Generated {datetime.date.today()} by `python -I tools/make_requirements_lock.py` from `pip freeze` of",
        f"# Python {platform.python_version()} ({platform.system()} {platform.release()}, {platform.machine()}).",
        "# Install:  python -m pip install -r requirements-lock.txt   (torch is the CPU build: index below)",
        "# requirements.txt (Streamlit Cloud, no torch) and environment.yml are unchanged; see docs/environment.md.",
        f"--extra-index-url {TORCH_INDEX}",
        "",
        "# --- imported directly by the project (module: example file) ---",
    ]
    for key in sorted(direct):
        name, mod, files = direct[key]
        if key not in pins:
            lines.append(f"# {name}: imported as {mod} but not installed in this interpreter")
            continue
        n, v = pins[key]
        lines.append(f"{n}=={v}{_marker(full.get(key, ''))}  # {mod}: {files[0]}" + (f" (+{len(files) - 1})" if len(files) > 1 else ""))
    lines += ["", "# --- required by the packages above ---"]
    for key in sorted(set(full) - set(direct)):
        if key in pins:
            n, v = pins[key]
            lines.append(f"{n}=={v}{_marker(full[key])}")
    if unmapped:
        lines += ["", f"# imported but not provided by any installed distribution: {', '.join(unmapped)}"]
    return "\n".join(lines) + "\n", imports, direct, full


def _marker(m: str) -> str:
    return f" ; {m}" if m else ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="print, do not write")
    ap.add_argument("--out", default=os.path.join(ROOT, "requirements-lock.txt"))
    a = ap.parse_args(argv)
    text, imports, direct, full = build()
    if a.check:
        print(text)
    else:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"wrote {a.out}: {len(direct)} direct + {len(set(full) - set(direct))} required distributions")


if __name__ == "__main__":
    main()
