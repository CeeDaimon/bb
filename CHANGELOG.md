# Changelog

All notable changes to `bb` are documented here.

## [v2.2.0] - 2026-12-26
### Added
- **3?5x Longer Free-Tier Endurance:** Wire-only stale tool-output folding (`compact_stale_tool_msgs`) after 2 turns + smart `60k` compaction cap + Scout-first `[T1:Scout]` (`flash`, `groq`) tiering.
- **Multi-Turn `/undo` Stack:** `TurnSnapshot` now preserves up to 10 turns of edits for step-by-step physical rollback.
- **Local Ollama Auto-Fallback:** Seamlessly falls back to a running `localhost:11434` Ollama model if all cloud keys are cooled.
- **`/quota` Dashboard:** Live view of active tier, per-key readiness/cooldown timers, Ollama status, and undo stack depth.
- **Windows Terminal Tab Status:** Live tab title & taskbar progress spinner while streaming.
- Fixed package-relative `/doctor` checks, editable `DENIED_PATHS`, and `pytest`-ready 28-test suite.

## [v2.1.0] - 2026-12-25
### Added
- **3-Tier Semantic Router:** Dynamic task tiering (`[T1:Scout]`, `[T2:Build]`, `[T3:Arch]`) to automatically route queries to the fastest / most capable model, plus manual `/tier 1|2|3|auto`.
- **Multi-Key Round-Robin Balancer:** Requests now cycle across key pools turn-by-turn to prevent hitting burst rate limits.
- **Physical `/undo` Rollback (`TurnSnapshot`):** In-memory file snapshots before any edit. Running `/undo` or pressing `Esc Esc` physically restores modified/deleted files on disk.
- **Codebase Navigation Tools:**
  - `repo_map`: Generates instant directory trees with top-level class/function symbols.
  - `git_status_diff`: Read-only snapshot of current branch, status, recent commits, and diff.
  - `multi_edit`: Atomic multi-hunk, multi-file replacement with one confirmation prompt.
- **New Commands:** `/explain` (codebase architectural walkthrough), `/test` (auto-detects project test runner), `/fix` (auto-diagnose & patch failing tests).
- Automated 23-test local validation suite (`tests/test_bb.py`).

---

## [v2.0.0] - 2026-12-24
### Added
- **Plan Mode:** Read-only planning mode (`/plan` or via `Shift+Tab`) for exploring complex code without accidental file edits.
- **Persistent Auto-Memory:** Automatic project learning saved to `MEMORY.md` (`/memory`, `/init`).
- **Git Workflows:** Built-in `/diff`, `/review`, and `/commit` commands.
- **Isolated Subagents:** `spawn_subagent` tool for background tasks without polluting conversation context (`/tasks`).
- **Web Fetch Tool:** Public documentation fetching with private-IP SSRF protection.
- **Hook Engine:** PreToolUse and PostToolUse lifecycle hooks (`hooks.json`, `/hooks`).
- **Auto-Compaction:** Automatic AI summary compaction when context reaches 85% limit.
- **Interactive UI:** Double `Ctrl+C` exit, double `Ctrl+D` (800ms) exit, `[Y/n | y* | n*]` bulk approvals, `@file` autocomplete.

---

## [v1.2.0] - 2026-12-24
### Added
- **Living Braille Portrait:** 14x30 Braille face with blinking, shimmering eyes and 5 reactive expressions (`idle`, `thinking`, `pout`, `happy`, `blush`).
- **Full-Width Braille Frozen Lake:** Transparent vector-proportioned winter diorama running beside the banner with 4 cycling scenes (`skate`, `hockey`, `fish`, `kite`).
- Official Claude Code keyboard shortcuts (`Alt+P` model swap, `Ctrl+G` external editor, `\ + Enter` multiline).

---

## [v1.1.0] - 2026-12-24
### Added
- Multi-key comma-separated pooling with zero-latency auto-rotation on 429/quota limits.
- 170+ rotating thinking spinner verbs and zero-G phrases.
- Real-time token consumption & throughput counter (`↑ in ↓ out · t/s`).

---

## [v1.0.1] - 2026-12-23
### Added
- Initial standalone terminal agent with custom 1:1 Braille ASCII logo.
- Native PowerShell tool integration, safety guard hook, and basic file tools (`read_file`, `write_file`, `edit_file`, `search_files`).