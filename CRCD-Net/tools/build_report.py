"""Assemble paper/report.md from the section drafts in paper/. The drafts stay the one source: edit them, not the report.

Order: abstract, introduction, related work, data and methods (methods.md sections 1-5; its section 6 repeats the
results), results, discussion, limitations, conclusion, references. Each draft's title line and its leading draft
notes (the "> ..." block) are dropped, and headings are shifted and renumbered to fit the report. "section 1.8" in a
draft means its own heading 1.8 and becomes the number that heading gets in the report.

Checks (the report is not written if an error is found):
  - error: a citation key that is not in the Verified section of paper/references.md;
  - error: "TODO" left in the included text;
  - warning: a cross-reference to another draft file (e.g. `limitations.md`), which should become a section
    reference in the final report. References to code and data files are intended and not listed;
  - warning: "section 1.8" where the draft has no heading 1.8.
The reference list holds only the keys cited, in key order.

    python -I tools/build_report.py            # -> paper/report.md
    python -I tools/build_report.py --check    # checks only, writes nothing
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
from typing import Dict, List, Optional, Sequence, Tuple, Union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(ROOT, "paper")
TITLE = "CRCD-Net: does SAR–optical cloud-gap filling help land-cover mapping? (draft report)"

Selector = Union[None, str, Sequence[str]]
# (report section title, draft file, selector). Selector None = the whole draft; a string = the one "## " section whose
# heading starts with it (its own heading dropped); a list = the "## " sections whose headings start with any of them.
PLAN: List[Tuple[str, str, Selector]] = [
    ("Abstract", "results_discussion.md", "Abstract"),
    ("Introduction", "introduction.md", None),
    ("Related work", "related_work.md", None),
    ("Data and methods", "methods.md", ("1.", "2.", "3.", "4.", "5.")),
    ("Results", "results_discussion.md", "1. Results"),
    ("Discussion", "results_discussion.md", "2. Discussion"),
    ("Limitations", "limitations.md", None),
    ("Conclusion", "results_discussion.md", "3. Conclusion"),
]
DRAFTS = ("introduction.md", "related_work.md", "methods.md", "results_discussion.md", "limitations.md")

KEY = r"[A-Z][A-Za-z]+\d{4}[a-z]?"
CITE = re.compile(rf"\[({KEY}(?:\s*,\s*{KEY})*)\]")
REF_LINE = re.compile(rf"^- \*\*\[({KEY})\]\*\*\s*(.*)$")
NUMBER = re.compile(r"^(?:\d+(?:\.\d+)*\.?|[A-Z]\.)\s+")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
SECTION = re.compile(r"\b([Ss]ection\s+)(\d+\.\d+)\b(?!\.\d)")


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def body_of(text: str) -> List[str]:
    """The draft without its '# ' title line and the draft-note block ('> ...') that follows it."""
    lines = text.splitlines()
    i = 0
    if lines and lines[0].startswith("# "):
        i = 1
    while i < len(lines) and (not lines[i].strip() or lines[i].startswith(">")):
        i += 1
    return lines[i:]


def _is_heading(line: str, in_code: bool) -> Optional[re.Match]:
    return None if in_code else HEADING.match(line)


def split_sections(lines: List[str]) -> Tuple[List[str], List[Tuple[str, List[str]]]]:
    """(preamble, [(text of the '## ' heading, its lines without the heading)])."""
    pre, secs, in_code = [], [], False
    for line in lines:
        if line.lstrip().startswith("```"):
            in_code = not in_code
        m = _is_heading(line, in_code)
        if m and len(m.group(1)) == 2:
            secs.append((m.group(2).strip(), []))
        elif secs:
            secs[-1][1].append(line)
        else:
            pre.append(line)
    return pre, secs


def select(lines: List[str], selector: Selector, name: str) -> List[str]:
    if selector is None:
        return lines
    pre, secs = split_sections(lines)
    if isinstance(selector, str):
        hits = [body for head, body in secs if head.startswith(selector)]
        if len(hits) != 1:
            raise ValueError(f"{name}: expected one '## {selector}...' section, found {len(hits)}")
        return hits[0]
    out = []
    for head, body in secs:
        if any(head.startswith(p) for p in selector):
            out += [f"## {head}"] + body
    if not out:
        raise ValueError(f"{name}: no section starts with any of {list(selector)}")
    return out


def renumber(lines: List[str], number: Optional[int], moved: Optional[Dict[str, str]] = None) -> List[str]:
    """Shift headings so the shallowest becomes '###', strip old numbers, and number '###' / '####' as n.i / n.i.j.
    `moved` collects old number -> new number, for the references to them."""
    in_code, levels = False, []
    for line in lines:
        if line.lstrip().startswith("```"):
            in_code = not in_code
        m = _is_heading(line, in_code)
        if m:
            levels.append(len(m.group(1)))
    shift = 3 - min(levels) if levels else 0
    out, in_code, i, j = [], False, 0, 0
    for line in lines:
        if line.lstrip().startswith("```"):
            in_code = not in_code
        m = _is_heading(line, in_code)
        if not m:
            out.append(line)
            continue
        level = min(6, len(m.group(1)) + shift)
        old = NUMBER.match(m.group(2).strip())
        title, new = NUMBER.sub("", m.group(2).strip()), ""
        if level == 3:
            i, j = i + 1, 0
            new = f"{number}.{i}"
        elif level == 4:
            j += 1
            new = f"{number}.{i}.{j}"
        if number is not None and new:
            title = f"{new} {title}"
            if old and moved is not None:
                moved[old.group(0).strip().rstrip(".")] = new
        if out and out[-1].strip():
            out.append("")  # a heading always follows a blank line
        out.append("#" * level + " " + title)
    return out


def verified_refs(text: str) -> Dict[str, str]:
    """key -> full entry line, from the '## Verified' section of references.md only."""
    out, inside = {}, False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Verified"
            continue
        m = REF_LINE.match(line) if inside else None
        if m:
            out[m.group(1)] = line
    return out


def citations(text: str) -> List[str]:
    keys = []
    for m in CITE.finditer(text):
        keys += [k.strip() for k in m.group(1).split(",")]
    return sorted(set(keys))


def build(paper_dir: str = PAPER, today: Optional[str] = None) -> Tuple[str, Dict]:
    parts = [f"# {TITLE}", "",
             f"> Generated by `tools/build_report.py` on {today or dt.date.today().isoformat()} from the drafts in "
             "`paper/`. Edit the drafts, not this file. Every result number comes from `docs/claims.md`.", ""]
    n, moved, places = 0, {}, []
    for title, name, selector in PLAN:
        lines = select(body_of(read(os.path.join(paper_dir, name))), selector, name)
        number = None if title == "Abstract" else n + 1
        n += number is not None
        parts.append(f"## {title}" if number is None else f"## {number}. {title}")
        chunk = renumber(lines, number, moved.setdefault(name, {}))
        while chunk and not chunk[0].strip():
            chunk.pop(0)
        while chunk and not chunk[-1].strip():
            chunk.pop()
        places.append((len(parts) + 1, name))
        parts += ["", "\n".join(chunk), ""]
    lost = []

    def point(m: re.Match, name: str) -> str:
        if m.group(2) not in moved[name]:
            lost.append(f"{name}: section {m.group(2)}")
        return m.group(1) + moved[name].get(m.group(2), m.group(2))

    for at, name in places:  # now that every heading of a draft has its number
        parts[at] = SECTION.sub(lambda m, name=name: point(m, name), parts[at])
    text = "\n".join(parts)
    refs = verified_refs(read(os.path.join(paper_dir, "references.md")))
    cited = citations(text)
    missing = [k for k in cited if k not in refs]
    todo = [ln.strip() for ln in text.splitlines() if "TODO" in ln]
    xrefs = sorted({m.group(0) for m in re.finditer(r"`(?:paper/)?(?:%s)`" % "|".join(map(re.escape, DRAFTS)), text)})
    text += "\n## References\n\n" + "\n".join(refs[k] for k in cited if k in refs) + "\n"
    return text, {"cited": cited, "missing": missing, "todo": todo, "draft_xrefs": xrefs, "lost": lost,
                  "unused_verified": sorted(set(refs) - set(cited))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="run the checks only; write nothing")
    ap.add_argument("--paper-dir", default=PAPER)
    a = ap.parse_args(argv)
    text, rep = build(a.paper_dir)
    print(f"{len(rep['cited'])} keys cited; {len(rep['unused_verified'])} verified keys unused: "
          f"{', '.join(rep['unused_verified']) or '-'}")
    for k in rep["missing"]:
        print(f"ERROR: [{k}] is cited but not in the Verified section of references.md")
    for t in rep["todo"]:
        print(f"ERROR: TODO left: {t[:100]}")
    if rep["draft_xrefs"]:
        print("warning: cross-references to draft files (turn into section references): " + ", ".join(rep["draft_xrefs"]))
    if rep["lost"]:
        print("warning: references to sections their draft does not have: " + ", ".join(rep["lost"]))
    if rep["missing"] or rep["todo"]:
        return 1
    if not a.check:
        out = os.path.join(a.paper_dir, "report.md")
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print(f"wrote {os.path.relpath(out, ROOT)} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
