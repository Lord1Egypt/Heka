#!/usr/bin/env python3
"""Heka — inject Fable-class operating discipline into AI CLI agents.

Zero dependencies (stdlib only). Appends a clearly-marked instruction block to
each CLI's global instruction file. Never removes or edits existing content;
fully reversible with --uninstall.
"""

import argparse
import datetime
import shutil
import sys
from pathlib import Path

VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parent
PAYLOAD_FILE = ROOT / "fable" / "FABLE.md"

BEGIN_PREFIX = "<!-- HEKA:FABLE:BEGIN"
BEGIN_LINE = (
    f"<!-- HEKA:FABLE:BEGIN v{VERSION} — managed by Heka "
    "(github.com/Lord1Egypt/Heka); edits inside this block will be overwritten -->"
)
END_LINE = "<!-- HEKA:FABLE:END -->"

HOME = Path.home()

ADAPTERS = {
    "claude": {
        "name": "Claude Code",
        "target": HOME / ".claude" / "CLAUDE.md",
        "detect_dirs": [HOME / ".claude"],
        "detect_bins": ["claude"],
    },
    "opencode": {
        "name": "OpenCode",
        "target": HOME / ".config" / "opencode" / "AGENTS.md",
        "detect_dirs": [HOME / ".config" / "opencode", HOME / ".opencode"],
        "detect_bins": ["opencode"],
    },
    "antigravity": {
        "name": "Antigravity CLI (agy)",
        "target": HOME / "GEMINI.md",
        "detect_dirs": [HOME / ".gemini" / "antigravity-cli"],
        "detect_bins": ["agy", "antigravity"],
    },
    "gemini": {
        "name": "Gemini CLI",
        "target": HOME / ".gemini" / "GEMINI.md",
        "detect_dirs": [HOME / ".gemini"],
        "detect_bins": ["gemini"],
    },
    "codex": {
        "name": "Codex CLI",
        "target": HOME / ".codex" / "AGENTS.md",
        "detect_dirs": [HOME / ".codex"],
        "detect_bins": ["codex"],
    },
}


def load_payload() -> str:
    if not PAYLOAD_FILE.is_file():
        sys.exit(f"heka: payload not found: {PAYLOAD_FILE}")
    return PAYLOAD_FILE.read_text(encoding="utf-8").strip()


def build_block(payload: str) -> str:
    stamp = datetime.date.today().isoformat()
    return f"{BEGIN_LINE}\n<!-- injected {stamp} -->\n\n{payload}\n\n{END_LINE}"


def detected(adapter: dict) -> bool:
    if any(d.exists() for d in adapter["detect_dirs"]):
        return True
    return any(shutil.which(b) for b in adapter["detect_bins"])


def strip_block(text: str) -> str:
    """Remove an existing Heka block, leaving everything else byte-identical."""
    start = text.find(BEGIN_PREFIX)
    if start == -1:
        return text
    end = text.find(END_LINE, start)
    if end == -1:  # corrupted block: refuse to guess, keep file untouched
        raise ValueError("found HEKA BEGIN marker without END marker")
    end += len(END_LINE)
    # also consume the blank lines we added around the block
    before = text[:start].rstrip("\n")
    after = text[end:].lstrip("\n")
    if before and after:
        return before + "\n\n" + after + ("\n" if not after.endswith("\n") else "")
    if before:
        return before + "\n"
    return after


def backup(target: Path) -> None:
    if target.is_file():
        shutil.copy2(target, target.with_name(target.name + ".heka.bak"))


def inject(target: Path, block: str, dry: bool = False) -> str:
    existing = target.read_text(encoding="utf-8") if target.is_file() else ""
    try:
        cleaned = strip_block(existing)
    except ValueError as exc:
        return f"SKIPPED ({exc})"
    body = cleaned.rstrip("\n")
    new_text = (body + "\n\n" if body else "") + block + "\n"
    if new_text == existing:
        return "up-to-date"
    if dry:
        return "would inject"
    backup(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(new_text, encoding="utf-8")
    return "re-injected (updated)" if BEGIN_PREFIX in existing else "injected"


def uninstall(target: Path, dry: bool = False) -> str:
    if not target.is_file():
        return "not present"
    existing = target.read_text(encoding="utf-8")
    if BEGIN_PREFIX not in existing:
        return "no heka block"
    try:
        cleaned = strip_block(existing)
    except ValueError as exc:
        return f"SKIPPED ({exc})"
    if dry:
        return "would remove"
    backup(target)
    if cleaned.strip():
        target.write_text(cleaned, encoding="utf-8")
    else:
        target.unlink()  # file existed only for the heka block
    return "removed"


def block_status(target: Path) -> str:
    if not target.is_file():
        return "—"
    text = target.read_text(encoding="utf-8")
    start = text.find(BEGIN_PREFIX)
    if start == -1:
        return "not injected"
    header = text[start : text.find("\n", start)]
    ver = header.split(" v", 1)[-1].split(" ", 1)[0] if " v" in header else "?"
    return f"injected v{ver}" + (" (outdated)" if ver != VERSION else "")


def select_adapters(args) -> dict:
    if args.only:
        names = [n.strip() for n in args.only.split(",") if n.strip()]
        unknown = [n for n in names if n not in ADAPTERS]
        if unknown:
            sys.exit(f"heka: unknown adapter(s): {', '.join(unknown)} "
                     f"(available: {', '.join(ADAPTERS)})")
        return {n: ADAPTERS[n] for n in names}
    if args.all:
        return ADAPTERS
    return {k: v for k, v in ADAPTERS.items() if detected(v)}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="heka",
        description="Inject Fable-class instructions into AI CLI agents (additive, reversible).",
    )
    p.add_argument("command", choices=["inject", "uninstall", "status"],
                   nargs="?", default="status")
    p.add_argument("--all", action="store_true",
                   help="target every known adapter, even if the CLI is not detected")
    p.add_argument("--only", metavar="A,B",
                   help=f"comma-separated adapters ({', '.join(ADAPTERS)})")
    p.add_argument("--project", metavar="DIR",
                   help="also inject into DIR/AGENTS.md for project-level use")
    p.add_argument("--dry-run", action="store_true", help="show actions without writing")
    p.add_argument("--version", action="version", version=f"heka {VERSION}")
    args = p.parse_args(argv)

    targets = {k: v["target"] for k, v in select_adapters(args).items()}
    names = {k: ADAPTERS[k]["name"] for k in targets}
    if args.project:
        proj = Path(args.project).resolve()
        if not proj.is_dir():
            sys.exit(f"heka: not a directory: {proj}")
        targets["project"] = proj / "AGENTS.md"
        names["project"] = f"Project ({proj.name})"

    if not targets:
        print("heka: no AI CLIs detected. Use --all or --only to force targets.")
        return 1

    width = max(len(n) for n in names.values()) + 2
    if args.command == "status":
        print(f"Heka v{VERSION} — Fable-class injection status\n")
        for key, target in targets.items():
            mark = "✓" if detected(ADAPTERS[key]) else "·" if key in ADAPTERS else "✓"
            print(f"  {mark} {names[key]:<{width}} {block_status(target):<22} {target}")
        return 0

    block = build_block(load_payload())
    failed = False
    for key, target in targets.items():
        if args.command == "inject":
            result = inject(target, block, dry=args.dry_run)
        else:
            result = uninstall(target, dry=args.dry_run)
        if result.startswith("SKIPPED"):
            failed = True
        print(f"  {names[key]:<{width}} {result:<22} {target}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
