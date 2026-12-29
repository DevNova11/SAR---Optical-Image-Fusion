"""Every link in the documents leads to a file, and the documents people start from name only files that exist."""
import glob
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)")
NAMED = re.compile(r"`((?:[\w.-]+/)+[\w.-]+\.(?:md|py|json|jsonl|tsv|csv|png|sh|ps1|toml|yml|txt|css|tsx|ts|sha256|proposed))`")

# Not records (docs/experiments.md, docs/program_status.md, docs/notes/, docs/proposals/): those may name what is gone.
LIVING = ["README.md", "DATA_CONTRACT.md", "docs/README.md", "docs/webapp.md", "docs/MODEL_CARD.md", "docs/DATA_CARD.md",
          "docs/reproduce.md", "docs/environment.md", "docs/claims.md", "logs/README.md", "results/README.md",
          "web/DESIGN.md", "web/PRODUCT.md", "paper/methods.md", "paper/limitations.md", "paper/results_discussion.md"]
# made on each computer, not kept in git
LOCAL = ("data/", "figures/", "web_cache/", "outputs/", "web/dist/", "web/node_modules/")


def _read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def _documents():
    found = [p for d in ("", "docs", "docs/notes", "docs/proposals", "docs/model_cards", "paper", "logs", "results", "web") for p in glob.glob(os.path.join(ROOT, d, "*.md"))]
    return sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in found)


@pytest.mark.parametrize("doc", _documents())
def test_links_lead_somewhere(doc):
    here = os.path.dirname(os.path.join(ROOT, doc))
    targets = {m.split("#")[0] for m in LINK.findall(_read(doc))}
    assert [t for t in sorted(targets) if t and not os.path.exists(os.path.join(here, t))] == []


@pytest.mark.parametrize("doc", LIVING)
def test_named_files_exist(doc):
    here = os.path.dirname(os.path.join(ROOT, doc))
    named = {n for n in NAMED.findall(_read(doc)) if not n.startswith(LOCAL)}
    assert [n for n in sorted(named) if not os.path.exists(os.path.join(ROOT, n)) and not os.path.exists(os.path.join(here, n))] == []


def test_pictures_in_the_documents_are_pictures():
    """The first scaffold left text files named .png behind."""
    for p in glob.glob(os.path.join(ROOT, "docs", "*.png")):
        with open(p, "rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n", p
