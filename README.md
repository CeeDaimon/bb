<div align="center">

# 🌸 bb

> **The aesthetic, fast agentic coding companion that lives in your terminal.**

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PyPI version](https://img.shields.io/pypi/v/bb-agent.svg)](https://pypi.org/project/bb-agent/)

</div>

---

## 🧭 Project Overview

`bb` is an autonomous, multi-brain AI coding companion engineered from the ground up for speed, reliability, and visual charm. While traditional terminal agents are bound to single-vendor rate limits and rigid configurations, `bb` acts as an **agnostic meta-agent**—routing tasks dynamically across multiple models, balancing request loads across key pools, and providing physical workspace safety guarantees.

Whether you are navigating legacy codebases, running automated test-fix loops, or managing complex Git workflows, `bb` combines rich terminal aesthetics (living Braille anime portraits and transparent winter dioramas) with rigorous engineering performance.

---

## 🌟 Architectural Pillars

### 1. 🧠 3-Tier Semantic Router
`bb` inspects prompt complexity and project context on every turn, sorting workloads across three distinct operational tiers:
- **[T1: Scout]** — Fast, low-latency queries for codebase exploration, grep searches, file reads, and quick lookups (Powered by lightweight models like Gemini Flash & Groq).
- **[T2: Build]** — Focused engineering tasks including single-file bug fixes, writing unit tests, and micro-edits.
- **[T3: Arch]** — Deep reasoning tasks reserved for Plan Mode, architectural restructuring, and multi-file refactoring (Powered by high-capacity models like Gemini Helium).

### 2. ⚡ Zero-Latency Multi-Key Round-Robin Pooling
Never get stalled by unexpected rate limits or quotas again. `bb` supports comma-separated key pools (`~/key`) with **automatic round-robin load balancing** and persistent session cooldown memory. If a key or model hits a `429` or quota ceiling, `bb` shifts seamlessly in the background with zero user interruption.

### 3. ⏪ Physical `/undo` Rollback (`TurnSnapshot`)
Mistakes happen during automated refactoring. `bb` takes local in-memory snapshots of files *before* executing modifications. If an edit goes wrong, typing `/undo` or pressing `Esc Esc` physically rolls back the files on disk instantly.

### 4. 🛠️ Comprehensive Agentic Coding Suite
- **Plan Mode (`/plan`):** A read-only sandbox mode allowing you to explore codebases without accidental file mutations.
- **Git Workflows (`/diff`, `/review`, `/commit`):** Instant repository diff checking, AI-powered security/bug reviews, and conventional commit generation.
- **Auto-Fix Loops (`/explain`, `/test`, `/fix`):** Automatic test runner detection (`pytest`, `npm test`, `cargo`, `go`), execution, and closed-loop patching.
- **Codebase Mapping (`repo_map` & `multi_edit`):** Deep AST-style symbol tree outline generation and atomic multi-file replacement.

---

## 📖 Table of Contents
- [Installation Guide](#️-installation-guide)
- [Configuration](#-configuration)
- [Common Commands](#️-common-commands)
- [Keyboard Shortcuts](#️-keyboard-shortcuts)
- [License](#-license)

---

## 🛠️ Installation Guide

### Prerequisites
- Python **3.10 or higher** installed and added to your system PATH.
- Git (recommended for repository workflows).

### Installing bb

```bash
# Recommended via pipx (isolated tool environment)
pipx install bb-agent

# Or standard pip
pip install --upgrade bb-agent
```

---

## 🔑 Configuration

Create or edit a text file named `key` inside your user home directory (`~/key` or `%USERPROFILE%\key`):

```powershell
notepad $HOME\key
```

Add your provider keys. You can provide multiple comma-separated backup keys for automatic rotation:

```env
GEMINI_API_KEY=your_gemini_key_1,your_gemini_key_2,your_gemini_key_3
OPENROUTER_API_KEY=your_openrouter_key
```

Launch your companion from any terminal window:
```bash
bb
```

---

## ⌨️ Common Commands

| Command | Description |
|---|---|
| `/tier [1\|2\|3\|auto]` | Lock or auto-route model execution tiers |
| `/plan <task>` | Enter read-only planning mode |
| `/undo` | Physically roll back files modified in the last turn |
| `/diff` | Colorized git diff and branch status |
| `/review` | AI code review for bugs and security issues |
| `/commit` | Generate a conventional commit message & stage changes |
| `/explain` | Architectural codebase walkthrough |
| `/test` | Auto-detect test runner and execute suite |
| `/fix` | Diagnose and auto-patch failing test output |
| `/face <mood>` | Set portrait expression (`idle`, `thinking`, `pout`, `happy`, `blush`) |
| `/lake <scene>` | Set lake scene (`skate`, `hockey`, `fish`, `kite`, `off`) |
| `/doctor` | Self-test system configuration and tool health |

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+C` (twice) | Clear draft (recalled via `Up`) or exit cleanly |
| `Ctrl+D` (twice in 800ms) | Exit agent when prompt is empty |
| `Shift+Tab` or `Alt+M` | Cycle execution/permission modes |
| `Alt+P` | Quick-switch models without wiping your prompt draft |
| `Esc Esc` | Clear current draft or rewind last turn |
| `Ctrl+G` or `Ctrl+X Ctrl+E` | Open prompt draft in VS Code (`$EDITOR`) |
| `Ctrl+S` | Stash / restore prompt draft |

---

## 📜 License

Distributed under the [MIT License](LICENSE).
