#!/usr/bin/env python3
"""Validate the structural contract of a generated DocThis HTML report."""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


class ReportParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.internal_links: list[str] = []
        self.scripts: list[str | None] = []
        self.svg_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if "id" in attributes and attributes["id"]:
            self.ids.append(attributes["id"])
        if tag == "a" and (href := attributes.get("href", "")):
            if href.startswith("#"):
                self.internal_links.append(href[1:])
        if tag == "script":
            self.scripts.append(attributes.get("src"))
        if tag == "svg":
            self.svg_count += 1


def validate(path: Path) -> list[str]:
    html = path.read_text(encoding="utf-8")
    parser = ReportParser()
    parser.feed(html)
    errors: list[str] = []

    if not html.lstrip().lower().startswith("<!doctype html>"):
        errors.append("missing HTML5 doctype")
    if len(parser.ids) != len(set(parser.ids)):
        errors.append("duplicate HTML ids")
    missing_links = sorted(set(parser.internal_links) - set(parser.ids))
    if missing_links:
        errors.append(f"internal links without targets: {', '.join(missing_links)}")
    if parser.svg_count == 0 and not re.search(r"createElementNS\([^)]*[\"']svg[\"']\)", html):
        errors.append("missing native SVG diagram renderer")
    for class_name in ("system", "service", "external", "data", "event", "warning", "neutral"):
        if f"diagram-node--{class_name}" not in html:
            errors.append(f"missing SVG semantic class: {class_name}")
    required_fragments = (
        "flow-animated",
        "<details",
        "searchRules",
        "renderDiagram",
        "diagram-tooltip",
        "mouseenter",
        "<title>",
    )
    for fragment in required_fragments:
        if fragment not in html:
            errors.append(f"missing required report feature: {fragment}")
    if not re.search(r"prefers-reduced-motion\s*:\s*reduce", html):
        errors.append("missing required report feature: prefers-reduced-motion: reduce")
    if re.search(r"<details\s+open\b", html):
        errors.append("rule accordions should start collapsed")
    return errors


def main() -> int:
    argument_parser = argparse.ArgumentParser(description=__doc__)
    argument_parser.add_argument("report", type=Path, help="generated HTML report")
    args = argument_parser.parse_args()
    errors = validate(args.report)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Valid DocThis report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())