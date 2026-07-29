#!/usr/bin/env python3
"""
build.py — static-site generator for creationsit.com

Renders templates/index.template.html and templates/cover.template.html
using content.json as the single source of truth, and writes the result
to index.html and cover.html (overwriting the current files — those are
build OUTPUT now, the templates are the real source).

Also populates dist/ with ONLY the files that should actually be public —
index.html, cover.html, images/, the CV PDF. dist/ is what should be
deployed to Cloudflare Pages (manually via the dashboard's "Upload assets",
or via `wrangler pages deploy dist`) — NOT the creationsit/ root, which also
contains templates/, build.py, content.json, and .git/ that have no business
being served on the live domain.

Usage:
    python build.py
"""
import json
import shutil
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

SITE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = SITE_DIR / "templates"
CONTENT_FILE = SITE_DIR / "content.json"
DIST_DIR = SITE_DIR / "dist"

# Only these are meant to be public. Anything else in SITE_DIR (content.json,
# templates/, build.py, .git/, .gitignore) stays out of dist/ on purpose.
PUBLIC_FILES = ["index.html", "cover.html", "Pulkit_Arora_CV_2026.pdf"]
PUBLIC_DIRS = ["images"]

# NOTE: autoescape is intentionally OFF. content.json deliberately stores
# raw HTML entities/tags (e.g. "<strong>", "&mdash;") inside strings like
# `about`, `coverBlurb`, hero tag text, etc. — those need to pass through
# untouched, exactly like they did when they were hardcoded in the HTML.
ENV = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=False,
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=True,
)


def load_content():
    with open(CONTENT_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def render(template_name, output_name, context):
    template = ENV.get_template(template_name)
    rendered = template.render(**context)
    out_path = SITE_DIR / output_name
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(rendered)
    print(f"  wrote {out_path}")


def populate_dist():
    """Copy only the public files into dist/ — this is the folder that
    should actually be uploaded/deployed to Cloudflare Pages."""
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)

    for name in PUBLIC_FILES:
        src = SITE_DIR / name
        if src.exists():
            shutil.copy2(src, DIST_DIR / name)
        else:
            print(f"  WARNING: expected public file missing, skipped: {name}")

    for name in PUBLIC_DIRS:
        src = SITE_DIR / name
        if src.exists():
            shutil.copytree(src, DIST_DIR / name)
        else:
            print(f"  WARNING: expected public dir missing, skipped: {name}")

    print(f"  dist/ ready at {DIST_DIR} — this is what should be deployed, not the repo root.")


def main():
    content = load_content()

    print("Building creationsit.com from content.json ...")
    render("index.template.html", "index.html", content)
    render("cover.template.html", "cover.html", content)
    populate_dist()
    print("Build complete.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
