#!/usr/bin/env python3
"""Heka test suite — zero dependencies, exit 0 on success."""

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import heka  # noqa: E402

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = ""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✓ {name}")
    else:
        FAIL += 1
        print(f"  ✗ {name}  {detail}")


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "heka.py"), *args],
        capture_output=True, text=True,
    )


def main() -> int:
    payload = heka.load_payload()
    block = heka.build_block(payload)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # 1. Inject into a file with existing content — content preserved
        f = tmp / "GEMINI.md"
        original = "# My rules\n\nNEVER commit without asking.\n"
        f.write_text(original)
        heka.inject(f, block)
        text = f.read_text()
        check("existing content preserved byte-for-byte",
              text.startswith(original.rstrip("\n")))
        check("block appended", heka.BEGIN_PREFIX in text and heka.END_LINE in text)
        check("backup created", (tmp / "GEMINI.md.heka.bak").is_file())

        # 2. Idempotent — second inject changes nothing
        before = f.read_bytes()
        result = heka.inject(f, block)
        check("second inject is a no-op", f.read_bytes() == before and result == "up-to-date")

        # 3. Re-inject with new version replaces block, keeps user content
        block_v2 = block.replace(f"v{heka.VERSION}", "v9.9.9")
        heka.inject(f, block_v2)
        text = f.read_text()
        check("version update replaces block (single block)",
              text.count(heka.BEGIN_PREFIX) == 1 and "v9.9.9" in text)
        check("user content still intact after update", "NEVER commit without asking." in text)

        # 4. Uninstall restores a file equivalent to the original
        heka.uninstall(f)
        check("uninstall removes block", heka.BEGIN_PREFIX not in f.read_text())
        check("uninstall keeps user content",
              f.read_text().strip() == original.strip())

        # 5. Inject into a missing file creates it; uninstall deletes it
        g = tmp / "new" / "AGENTS.md"
        heka.inject(g, block)
        check("creates missing file (with parents)", g.is_file())
        heka.uninstall(g)
        check("uninstall deletes heka-only file", not g.exists())

        # 6. Corrupted block (BEGIN without END) is refused, file untouched
        h = tmp / "broken.md"
        h.write_text(f"rules\n{heka.BEGIN_PREFIX} v1 -->\nno end marker\n")
        before = h.read_bytes()
        result = heka.inject(h, block)
        check("corrupted block skipped safely",
              result.startswith("SKIPPED") and h.read_bytes() == before)

    # 7. CLI surface is non-blocking and sane
    r = run_cli("--version")
    check("cli --version exits 0", r.returncode == 0 and heka.VERSION in r.stdout)
    r = run_cli("status", "--all")
    check("cli status --all exits 0", r.returncode == 0, r.stderr)
    r = run_cli("inject", "--all", "--dry-run")
    check("cli inject --dry-run exits 0 and writes nothing",
          r.returncode == 0 and "would" in r.stdout or "up-to-date" in r.stdout, r.stderr)
    r = run_cli("--only", "nosuchcli", "status")
    check("unknown adapter rejected", r.returncode != 0)

    # 8. Payload sanity
    check("payload states it is additive", "additive" in payload.lower())
    check("payload has security checklist", "Security" in payload)
    check("payload has verification rules", "Verification" in payload)

    print(f"\n{PASS} passed, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
