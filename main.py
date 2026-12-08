#!/usr/bin/env python3
"""One-Shot TypeScript Prompt Formula.

Writes the reusable prompt formula a developer pastes to an AI coding
agent to ship a clean, zero-bug TypeScript app in a single pass.

Architecture: a table of labelled blocks. Each block is a (heading,
lines, numbered) triple held in a plain list; the renderer prints the
heading, then the lines, numbering them when the block asks for it, and
joins the blocks with blank lines. Nothing is read from the clock, the
network, or the environment (besides the output directory), and there is
no randomness, so two runs write byte-identical output by construction.

Usage:
    python3 main.py            # writes /output/entry.txt
    MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.txt
"""

import os
import sys

# The formula itself, as data: (heading, lines, numbered?). Numbered
# blocks get "1. ", "2. " ... prefixes from the renderer, so the text
# never carries its own numbering to drift out of sync.
BLOCKS = [
    ("ROLE", [
        "You are a TypeScript engineer. Ship {APP} - {FEATURES} - "
        "in one pass, production-ready.",
    ], False),
    ("NON-NEGOTIABLES", [
        "Strict mode on. No any, no as casts, no @ts-ignore, no "
        "eslint-disable. Type every value and return.",
        "Every fallible call returns Result<T, E> or throws a typed "
        "error. No silent catch, no unhandled rejection.",
        "Validate inputs at the boundary. Pure functions first. "
        "Never mutate shared state.",
        "Tests first: a unit test per branch, a failing-input test per "
        "error path. npm test must be green.",
        "npm run build && npm run lint must pass with zero errors and "
        "zero warnings.",
    ], True),
    ("VERIFY BEFORE YOU CALL IT DONE", [
        "Run build, lint, and tests; paste the passing output as proof. "
        "If a check fails, fix the cause, never the check, then re-run "
        "all three. No TODOs or stubs left.",
    ], False),
    ("PARAMETERS", [
        "Fill in {APP}, {FEATURES}, {STACK} for each project. If a "
        "requirement is unclear, pick the strictest safe reading. "
        "STACK: {STACK}.",
        "SHORT: strict types, typed errors, tests, green build+lint, "
        "proof.",
    ], False),
]

MAX_CHARS = 1000


def render(blocks):
    """Join the blocks into the single paste-ready formula text."""
    parts = []
    for heading, lines, numbered in blocks:
        parts.append(heading + ":")
        for index, line in enumerate(lines, 1):
            parts.append(("%d. " % index if numbered else "") + line)
    return "\n".join(parts) + "\n"


def main():
    text = render(BLOCKS)
    if len(text) > MAX_CHARS:
        raise SystemExit(
            "formula is %d chars, over the %d-char cap" % (len(text), MAX_CHARS)
        )
    if not text.strip():
        raise SystemExit("formula is empty")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print("wrote %s (%d chars)" % (path, len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
