# Heka 𓎛𓂓 — Make Any AI CLI Work Fable-Class

**Heka** (the ancient Egyptian god of magic) injects **Fable-class operating
discipline** into the AI coding CLIs you already use — Claude Code, OpenCode,
Antigravity, Gemini CLI, Codex CLI — **without removing or changing a single
byte of your existing instructions**. It only adds.

![demo](demo.gif)

## What it actually does (honest version)

No prompt can change a model's weights — Sonnet or Opus won't literally become
Fable 5. But most of the gap you *feel* — bad choices, leftover vulnerabilities,
"done!" claims that were never tested, over-engineered code, stopping halfway —
is **behavioral**, and behavior is exactly what instructions control.

Heka's payload ([`fable/FABLE.md`](fable/FABLE.md)) distills the working
discipline Anthropic publishes as official prompting guidance for its
Fable-class models, plus a hard security checklist:

1. **Act when ready** — no overplanning, no stopping mid-task, no permission-asking on reversible steps
2. **Understand before you touch** — read before edit, fix root causes
3. **Simplest thing that works well** — no overengineering, no stubs, no dead code
4. **Security non-negotiables** — secrets, injection, path traversal, deserialization, fail-closed
5. **Grounded claims only** — never say "done" without a command output proving it
6. **Best-choice engineering** — boring and proven beats clever, lessons recorded for next time
7. **Lead with the outcome** — readable summaries, honest reporting of failures

## Install

```sh
curl -fsSL https://raw.githubusercontent.com/Lord1Egypt/Heka/main/install.sh | bash
```

or manually:

```sh
git clone https://github.com/Lord1Egypt/Heka ~/.heka
python3 ~/.heka/heka.py inject          # detected CLIs only
```

## Usage

```sh
python3 heka.py status                  # what's installed where
python3 heka.py inject                  # inject into detected CLIs
python3 heka.py inject --all            # inject into every known adapter
python3 heka.py inject --only claude,opencode
python3 heka.py inject --project ~/my-repo   # project-level AGENTS.md
python3 heka.py uninstall               # remove the block everywhere, cleanly
python3 heka.py inject --dry-run        # preview without writing
```

## Supported CLIs

| CLI | Instruction file |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` |
| Antigravity (`agy`) | `~/GEMINI.md` |
| Gemini CLI | `~/.gemini/GEMINI.md` |
| Codex CLI | `~/.codex/AGENTS.md` |
| Anything reading `AGENTS.md` | `--project DIR` |

Details and the block format: [`docs/ADAPTERS.md`](docs/ADAPTERS.md).

## Safety guarantees

- **Additive only** — your existing rules are preserved byte-for-byte; the
  payload itself declares that your instructions win on any conflict.
- **Idempotent** — run it as often as you like; same version is a no-op.
- **Reversible** — `uninstall` removes exactly the marked block.
- **Backed up** — every touched file gets a `*.heka.bak` first.
- **Fail-safe** — a corrupted marker means Heka refuses to touch that file.
- **Zero dependencies** — Python 3.8+ stdlib only.

## Verify

```sh
python3 tools/test_all.py    # 18 checks: preservation, idempotency, uninstall, corruption safety
```

## License

MIT — see [LICENSE](LICENSE).
