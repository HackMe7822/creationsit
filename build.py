#!/usr/bin/env python3
"""
build.py — static-site generator for creationsit.com

Renders templates/index.template.html and templates/cover.template.html
using content.json as the single source of truth, and writes the result
to index.html and cover.html (overwriting the current files — those are
build OUTPUT now, the templates are the real source).

Run this any time content.json changes, then deploy the folder as-is.
Usage:
    python build.py
"""
import json
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

SITE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = SITE_DIR / "templates"
CONTENT_FILE = SITE_DIR / "content.json"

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


def main():
    content = load_content()

    print("Building creationsit.com from content.json ...")
    render("index.template.html", "index.html", content)
    render("cover.template.html", "cover.html", content)
    print("Build complete.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
