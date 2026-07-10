# Adapters — where Heka injects

Heka appends one marked block to each CLI's **global instruction file**. It
never edits, reorders, or removes anything outside its own markers, and it
writes a `*.heka.bak` backup before every change.

| Adapter | CLI | Target file | Detection |
|---|---|---|---|
| `claude` | Claude Code | `~/.claude/CLAUDE.md` | `~/.claude/` or `claude` on PATH |
| `opencode` | OpenCode | `~/.config/opencode/AGENTS.md` | `~/.config/opencode/`, `~/.opencode/`, or `opencode` on PATH |
| `antigravity` | Antigravity CLI (`agy`) | `~/GEMINI.md` | `~/.gemini/antigravity-cli/` or `agy` on PATH |
| `gemini` | Gemini CLI | `~/.gemini/GEMINI.md` | `~/.gemini/` or `gemini` on PATH |
| `codex` | Codex CLI | `~/.codex/AGENTS.md` | `~/.codex/` or `codex` on PATH |
| `--project DIR` | any agent reading `AGENTS.md` | `DIR/AGENTS.md` | explicit |

## The block format

```markdown
<!-- HEKA:FABLE:BEGIN v1.0.0 — managed by Heka (...); edits inside this block will be overwritten -->
<!-- injected 2026-07-10 -->

# ⚡ Fable-Class Operating Discipline
...payload from fable/FABLE.md...

<!-- HEKA:FABLE:END -->
```

- **Idempotent** — re-running `inject` with the same version is a no-op.
- **Upgradeable** — a newer Heka replaces only the marked block.
- **Reversible** — `uninstall` removes only the block; a file Heka created
  from scratch is deleted entirely.
- **Fail-safe** — a corrupted block (BEGIN without END) is skipped and
  reported; the file is never touched on uncertainty.

## Adding a new CLI

Add one entry to `ADAPTERS` in `heka.py` (target file + detection dirs/bins)
and a test if the injection point has quirks. Any agent that reads a Markdown
instruction file works.
