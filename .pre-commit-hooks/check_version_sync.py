#!/usr/bin/env python3
# Copyright 2026 Broadcom Corporation
# SPDX-License-Identifier: Apache-2.0
"""
Enforce that every ``ppbt`` package's ``__version__`` matches the base.

The ppbt repo ships three PyPI packages -- the base ``ppbt`` wheel plus
two sibling ``ppbt-cross-{aarch64,x86_64}-linux-gnu`` wheels -- and each
has its own ``__version__`` string in a different file.  ``setup.cfg``
reads the string via ``attr:`` to stamp the wheel.  If the strings
drift, the release workflow still succeeds (PyPI's ``skip-existing``
swallows the resulting duplicate-filename upload), but the cross wheels
silently ship under the previous version and their new bits never land
on PyPI.

This hook fails fast at commit / pre-release time when any of the three
``__version__`` strings diverge.
"""
import pathlib
import re
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

# ``name -> path to the file that owns the authoritative __version__ for
# that PyPI package``.  The base package is first by convention; it is
# the source of truth.  Cross packages must track it.
VERSION_SOURCES = {
    "ppbt": REPO_ROOT / "src" / "ppbt" / "common.py",
    "ppbt-cross-x86_64-linux-gnu": (
        REPO_ROOT
        / "packages"
        / "cross-x86_64-linux-gnu"
        / "src"
        / "ppbt_cross_x86_64_linux_gnu"
        / "__init__.py"
    ),
    "ppbt-cross-aarch64-linux-gnu": (
        REPO_ROOT
        / "packages"
        / "cross-aarch64-linux-gnu"
        / "src"
        / "ppbt_cross_aarch64_linux_gnu"
        / "__init__.py"
    ),
}

VERSION_RE = re.compile(r'^__version__\s*=\s*"([^"]+)"\s*$', re.MULTILINE)


def read_version(path):
    """Extract the ``__version__`` string literal from ``path``."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"
    match = VERSION_RE.search(text)
    if match is None:
        return None, f'no ``__version__ = "..."`` line found in {path}'
    return match.group(1), None


def main():
    versions = {}
    errors = []
    for pkg, path in VERSION_SOURCES.items():
        version, err = read_version(path)
        if err is not None:
            errors.append(err)
            continue
        versions[pkg] = (version, path)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr, flush=True)
        return 1

    base_pkg = "ppbt"
    base_version, base_path = versions[base_pkg]
    mismatches = [
        (pkg, version, path)
        for pkg, (version, path) in versions.items()
        if version != base_version
    ]
    if not mismatches:
        return 0

    print(
        f"ERROR: cross ``__version__`` strings must match "
        f"``{base_pkg}.__version__``:",
        file=sys.stderr,
        flush=True,
    )
    print(
        f"  {base_pkg}: {base_version}  ({base_path.relative_to(REPO_ROOT)})",
        file=sys.stderr,
        flush=True,
    )
    for pkg, version, path in mismatches:
        print(
            f"  {pkg}: {version}  ({path.relative_to(REPO_ROOT)})",
            file=sys.stderr,
            flush=True,
        )
    print(
        f"\nBump the mismatched ``__version__`` strings to "
        f"``{base_version}`` to match.",
        file=sys.stderr,
        flush=True,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
