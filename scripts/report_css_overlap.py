#!/usr/bin/env python3
"""Inventory repeated selectors without claiming that any rule is redundant."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import tinycss2

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FILES = [ROOT / "templates/static/css/app.css", ROOT / "templates/static/css/console.css"]


def selectors(tokens):
    # Split only top-level commas: function/block tokens such as :is(a,b) stay intact.
    groups, current = [], []
    for token in tokens:
        if token.type == "literal" and token.value == ",":
            groups.append(tinycss2.serialize(current).strip())
            current = []
        else:
            current.append(token)
    groups.append(tinycss2.serialize(current).strip())
    return groups


def inventory(files):
    groups, directives, errors = {}, [], []
    order = 0
    def walk(nodes, path, context):
        nonlocal order
        for node in nodes:
            if node.type == "error":
                errors.append(f"{path}:{node.source_line}: {node.message}")
            elif node.type == "at-rule":
                label = "@" + node.lower_at_keyword + " " + tinycss2.serialize(node.prelude).strip()
                if node.lower_at_keyword == "layer" and not tinycss2.serialize(node.prelude).strip():
                    label += f"<anonymous {path}:{node.source_line}:{node.source_column}>"
                order += 1
                directives.append({"file": str(path), "line": node.source_line, "order": order, "context": context,
                                   "directive": label, "has_block": node.content is not None})
                if node.content is None:
                    continue
                elif node.lower_at_keyword not in {"keyframes", "-webkit-keyframes", "font-face", "page", "property"}:
                    walk(tinycss2.parse_rule_list(node.content, skip_comments=True, skip_whitespace=True), path, context + [label])
            elif node.type == "qualified-rule":
                order += 1
                declarations = tinycss2.parse_declaration_list(node.content, skip_comments=True, skip_whitespace=True)
                for declaration in declarations:
                    if declaration.type == "error":
                        errors.append(f"{path}:{declaration.source_line}: {declaration.message}")
                values = [{"property": d.lower_name, "value": tinycss2.serialize(d.value).strip(), "important": d.important}
                          for d in declarations if d.type == "declaration"]
                for selector in selectors(node.prelude):
                    groups.setdefault(selector, []).append({"file": str(path), "line": node.source_line,
                        "order": order, "context": context, "declarations": values})
    for file in files:
        path = Path(file)
        walk(tinycss2.parse_stylesheet(path.read_text(encoding="utf-8"), skip_comments=True, skip_whitespace=True), path, [])
    if errors:
        raise ValueError("\n".join(errors))
    return {"files_in_assumed_order": [str(p) for p in files], "directives": directives,
            "overlaps": {key: value for key, value in sorted(groups.items()) if len(value) > 1}}


def main():
    files = [Path(p) for p in sys.argv[1:]] or DEFAULT_FILES
    print(json.dumps(inventory(files), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
