import hashlib
import html as _html
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

OVERHAUL_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "web_fetch",
            "description": "Fetch a public http/https webpage or docs URL and return clean readable text.",
            "parameters": {
                "type": "object",
                "properties": {"url": {"type": "string", "description": "http:// or https:// URL"}},
                "required": ["url"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "spawn_subagent",
            "description": "Delegate an isolated sub-task (explore codebase or analyze) in a separate context window and return its summary.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {"type": "string", "description": "Clear, self-contained task for the subagent"},
                    "mode": {"type": "string", "enum": ["explore", "general"]},
                },
                "required": ["task"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "remember_note",
            "description": "Save a concise preference, rule, or project learning to persistent auto-memory (MEMORY.md).",
            "parameters": {
                "type": "object",
                "properties": {"note": {"type": "string", "description": "Short 1-line note to remember"}},
                "required": ["note"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "repo_map",
            "description": "Fast codebase tree + top-level class/function symbol outline so you understand the project in one step.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string"},
                    "max_depth": {"type": "integer"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "git_status_diff",
            "description": "Read-only Git snapshot: current branch, status, last 5 commits, diff stat, and diff.",
            "parameters": {
                "type": "object",
                "properties": {"directory": {"type": "string"}},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "multi_edit",
            "description": "Atomically apply multiple exact text replacements across one or more files with a single approval.",
            "parameters": {
                "type": "object",
                "properties": {
                    "edits": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "path": {"type": "string"},
                                "old_text": {"type": "string"},
                                "new_text": {"type": "string"},
                            },
                            "required": ["path", "old_text", "new_text"],
                        },
                    }
                },
                "required": ["edits"],
            },
        },
    },
]


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._skip = 0
        self._out: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self._skip += 1
        elif tag in ("p", "br", "div", "li", "h1", "h2", "h3", "h4", "tr"):
            self._out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self._skip > 0:
            self._skip -= 1

    def handle_data(self, data):
        if self._skip == 0 and data.strip():
            self._out.append(data.strip() + " ")

    def text(self) -> str:
        raw = _html.unescape("".join(self._out))
        return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]+", " ", raw)).strip()


def web_fetch(url: str) -> str:
    parsed = urllib.parse.urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return "Blocked: only public http:// or https:// URLs are allowed."
    host = parsed.hostname
    try:
        infos = socket.getaddrinfo(host, None)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0].split("%")[0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return f"Blocked: private/local network address ({ip}) is not allowed."
    except Exception as ex:
        return f"Error resolving host {host}: {ex}"
    req = urllib.request.Request(url, headers={"User-Agent": "bb-cli/2.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            ctype = (r.headers.get("Content-Type") or "").lower()
            raw = r.read(400_000).decode("utf-8", errors="replace")
        if "html" in ctype or "<html" in raw[:400].lower():
            p = _TextExtractor()
            p.feed(raw)
            txt = p.text()
        else:
            txt = raw.strip()
        return (txt[:12000] + ("\n... [truncated]" if len(txt) > 12000 else "")) or "(empty page)"
    except Exception as ex:
        return f"Error fetching URL: {ex}"


def _repo_slug(cwd: Path) -> str:
    key = os.path.normcase(os.path.abspath(str(cwd)))
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", cwd.name or "root")[:24]
    return f"{safe}-{h}"


def memory_file_for(app_dir: Path, cwd: Path) -> Path:
    return app_dir / "memory" / _repo_slug(cwd) / "MEMORY.md"


def load_auto_memory(app_dir: Path, cwd: Path) -> tuple[str, str | None]:
    mf = memory_file_for(app_dir, cwd)
    if not mf.is_file():
        return ("", None)
    lines = mf.read_text(encoding="utf-8", errors="ignore").splitlines()[:200]
    txt = "\n".join(lines)[:25000].strip()
    return (txt, f"memory/{mf.parent.name}/MEMORY.md") if txt else ("", None)


def remember_note(app_dir: Path, cwd: Path, note: str) -> str:
    note = " ".join(note.strip().splitlines())
    if not note:
        return "Error: empty note."
    mf = memory_file_for(app_dir, cwd)
    mf.parent.mkdir(parents=True, exist_ok=True)
    existing = mf.read_text(encoding="utf-8", errors="ignore").splitlines() if mf.is_file() else ["# Auto Memory"]
    stamp = time.strftime("%Y-%m-%d")
    existing.append(f"- [{stamp}] {note}")
    mf.write_text("\n".join(existing[-200:]) + "\n", encoding="utf-8")
    return f"Saved to {mf}"


def load_hooks(app_dir: Path) -> dict[str, list[dict]]:
    hf = app_dir / "hooks.json"
    if not hf.is_file():
        return {}
    try:
        data = json.loads(hf.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def run_hooks(event: str, tool_name: str, tool_input: dict, app_dir: Path, extra: dict | None = None) -> tuple[bool, str]:
    hooks = load_hooks(app_dir).get(event, [])
    if not hooks:
        return (True, "")
    payload = json.dumps({"event": event, "tool_name": tool_name, "tool_input": tool_input, **(extra or {})})
    for entry in hooks:
        matcher = str(entry.get("matcher", "") or "")
        if matcher and not re.search(matcher, tool_name):
            continue
        cmd = str(entry.get("command", "")).strip()
        if not cmd:
            continue
        try:
            proc = subprocess.run(
                cmd, shell=True, input=payload, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=int(entry.get("timeout", 10)),
            )
            if event == "PreToolUse" and proc.returncode == 2:
                reason = (proc.stderr or proc.stdout or "blocked by hook").strip()
                return (False, reason)
        except Exception:
            pass
    return (True, "")


def load_all_commands(app_dir: Path, cwd: Path, builtin_skills: dict[str, str]) -> dict[str, str]:
    cmds = dict(builtin_skills)
    for skill_dir in (app_dir / "skills",):
        if skill_dir.is_dir():
            for md in skill_dir.glob("*/SKILL.md"):
                name = md.parent.name.lower()
                if name == "banner":
                    continue
                body = re.sub(r"^---.*?---\s*", "", md.read_text(encoding="utf-8", errors="ignore"), flags=re.DOTALL).strip()
                if body:
                    cmds[name] = body
    for cmd_dir in (app_dir / "commands", cwd / ".bb" / "commands", cwd / ".claude" / "commands"):
        if cmd_dir.is_dir():
            for md in cmd_dir.rglob("*.md"):
                name = md.stem.lower()
                body = re.sub(r"^---.*?---\s*", "", md.read_text(encoding="utf-8", errors="ignore"), flags=re.DOTALL).strip()
                if body:
                    cmds[name] = body
    return cmds


def cmd_init(cwd: Path) -> str:
    target = cwd / "BB.md"
    if target.exists():
        ans = input(f"  {target.name} exists — overwrite? [y/N] ").lstrip("\ufeff").strip().lower()
        if ans not in ("y", "yes"):
            return "Cancelled."
    stack = []
    if (cwd / "pyproject.toml").exists() or (cwd / "requirements.txt").exists() or list(cwd.glob("*.py")):
        stack.append("Python")
    if (cwd / "package.json").exists():
        stack.append("Node.js / TypeScript")
    if (cwd / "Cargo.toml").exists():
        stack.append("Rust")
    if (cwd / "go.mod").exists():
        stack.append("Go")
    top = sorted(p.name + ("/" if p.is_dir() else "") for p in cwd.iterdir() if not p.name.startswith("."))[:20]
    content = (
        f"# {cwd.name} — Project Instructions\n\n"
        f"- Stack: {', '.join(stack) if stack else 'General'}\n"
        f"- Top-level: {', '.join(top)}\n\n"
        "## Rules\n"
        "- Run relevant tests after code edits before finishing.\n"
        "- Keep changes minimal and explain breaking edits first.\n"
    )
    target.write_text(content, encoding="utf-8")
    return f"Created {target}"


def cmd_diff(cwd: Path, con, colors: dict) -> int:
    p1 = subprocess.run(["git", "status", "-sb"], cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p1.returncode != 0:
        con.print(f"[{colors['muted']}]not a git repository.[/]")
        return 2
    p2 = subprocess.run(["git", "diff"], cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    p3 = subprocess.run(["git", "diff", "--cached"], cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    out_lines = [p1.stdout.strip()] + (p3.stdout + "\n" + p2.stdout).splitlines()
    shown = 0
    for ln in out_lines[:100]:
        if not ln and shown == 0:
            continue
        col = colors["green"] if ln.startswith("+") and not ln.startswith("+++") else (
            colors["red"] if ln.startswith("-") and not ln.startswith("---") else (
                colors["cyan"] if ln.startswith("@@") else colors["muted"]
            )
        )
        con.print(f"[{col}]{ln}[/]")
        shown += 1
    if len(out_lines) > 100:
        con.print(f"[{colors['muted']}]... (+{len(out_lines) - 100} lines)[/]")
    return min(shown + 2, 102)


def cmd_context(messages: list[dict], in_tok: int, limit: int, con, colors: dict):
    sys_chars = sum(len(str(m.get("content", ""))) for m in messages if m.get("role") == "system")
    chat_chars = sum(len(str(m.get("content", ""))) for m in messages if m.get("role") != "system")
    pct = min(100, int(round((in_tok / limit) * 100))) if in_tok > 0 else 0
    filled = int(round(pct / 5))
    bar = ("█" * filled) + ("░" * (20 - filled))
    col = colors["red"] if pct >= 85 else (colors["yellow"] if pct >= 60 else colors["green"])
    con.print(
        f"[{col}]{bar}[/] {pct}% ({in_tok:,} / {limit:,} tok)\n"
        f"  [{colors['blue']}]system+memory[/] ~{sys_chars // 4:,} tok   "
        f"[{colors['cyan']}]chat+tools[/] ~{chat_chars // 4:,} tok   "
        f"[{colors['muted']}]msgs={len(messages) - 1}[/]"
    )


def cmd_doctor(app_dir: Path, key_pools: dict, cooldowns: dict, con, colors: dict):
    pkg_dir = Path(__file__).parent
    checks = [
        ("Python", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}", True),
        ("express.py", "loaded", (pkg_dir / "express.py").is_file()),
        ("banner.txt", "ok", (pkg_dir / "banner.txt").is_file()),
        ("Key pools", ", ".join(f"{k}({len(v)})" for k, v in key_pools.items()) or "none", bool(key_pools)),
        ("Hooks", f"{sum(len(v) for v in load_hooks(app_dir).values())} configured", True),
        ("git", shutil.which("git") or "missing", bool(shutil.which("git"))),
        ("VS Code", shutil.which("code.cmd") or shutil.which("code") or "missing", bool(shutil.which("code.cmd") or shutil.which("code"))),
        ("Active cooldowns", str(len(cooldowns)), True),
    ]
    for k, v, ok in checks:
        dot = f"[{colors['green']}]ok[/]" if ok else f"[{colors['red']}]miss[/]"
        con.print(f"  {dot}  [{colors['blue']}]{k:<16}[/] {v}")


def spawn_subagent(
    task: str,
    mode: str,
    client,
    model_id: str,
    provider: str,
    exec_fn,
    base_tools: list[dict],
    subagent_log: list[dict],
    admin: bool,
) -> str:
    t0 = time.perf_counter()
    ro_names = {"read_file", "search_files", "grep_content", "web_fetch"}
    sub_tools = [t for t in base_tools if t["function"]["name"] in ro_names] if mode == "explore" else [
        t for t in base_tools if t["function"]["name"] != "spawn_subagent"
    ]
    sub_msgs: list[dict] = [
        {"role": "system", "content": f"You are a focused {mode} subagent of bb. Solve the task concisely and return only the key findings."},
        {"role": "user", "content": task},
    ]
    for _ in range(8):
        send = []
        for m in sub_msgs:
            nm = dict(m)
            if nm.get("tool_calls"):
                if not nm.get("content"):
                    nm.pop("content", None)
                if provider != "gemini":
                    nm["tool_calls"] = [{k: v for k, v in tc.items() if k != "extra_content"} for tc in nm["tool_calls"]]
            send.append(nm)
        try:
            resp = client.chat.completions.create(model=model_id, messages=send, tools=sub_tools, stream=False)
        except Exception as ex:
            subagent_log.append({"mode": mode, "task": task[:45], "sec": round(time.perf_counter() - t0, 1), "status": "err"})
            return f"Subagent error: {ex}"
        msg = resp.choices[0].message
        tcs = getattr(msg, "tool_calls", None) or []
        if not tcs:
            ans = (msg.content or "").strip() or "(no output)"
            subagent_log.append({"mode": mode, "task": task[:45], "sec": round(time.perf_counter() - t0, 1), "status": "done"})
            return ans[:8000]
        raw_tcs = []
        for idx, tc in enumerate(tcs):
            entry = {
                "id": tc.id or f"sub_{idx}",
                "type": "function",
                "function": {"name": tc.function.name, "arguments": tc.function.arguments or "{}"},
            }
            ec = getattr(tc, "extra_content", None) or ((getattr(tc, "model_extra", None) or {}).get("extra_content"))
            if ec:
                entry["extra_content"] = ec
            raw_tcs.append(entry)
        sub_msgs.append({"role": "assistant", "tool_calls": raw_tcs})
        for tc in raw_tcs:
            fn = tc["function"]["name"]
            try:
                args = json.loads(tc["function"]["arguments"])
            except Exception:
                args = {}
            res = web_fetch(str(args.get("url", ""))) if fn == "web_fetch" else exec_fn(
                fn, args, "manual" if mode != "explore" else "plan", admin, False
            )
            sub_msgs.append({"role": "tool", "tool_call_id": tc["id"], "name": fn, "content": res})
    subagent_log.append({"mode": mode, "task": task[:45], "sec": round(time.perf_counter() - t0, 1), "status": "capped"})
    return "Subagent reached max steps without final summary."

_SYM_RE = re.compile(
    r"^(?:async\s+def|def|class)\s+([A-Za-z_]\w*)|"
    r"^(?:export\s+)?(?:async\s+)?(?:function|class|interface|type)\s+([A-Za-z_]\w*)|"
    r"^(?:pub\s+)?(?:fn|struct|enum|impl|trait)\s+([A-Za-z_]\w*)|"
    r"^func\s+(?:\([^)]+\)\s*)?([A-Za-z_]\w*)"
)
_SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", "$Recycle.Bin", ".mypy_cache", ".pytest_cache"}


def _extract_symbols(fp: Path, cap: int = 8) -> list[str]:
    if fp.suffix.lower() not in (".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs"):
        return []
    try:
        if fp.stat().st_size > 256_000:
            return []
        syms = []
        for ln in fp.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = _SYM_RE.match(ln)
            if m:
                name = next((g for g in m.groups() if g), "")
                if name and not name.startswith("_"):
                    syms.append(name)
                    if len(syms) >= cap:
                        break
        return syms
    except Exception:
        return []


def repo_map(directory: str = ".", max_depth: int = 3, deny_fn=None) -> str:
    root = Path(os.path.expanduser(directory or "."))
    if not root.is_dir():
        return f"Error: directory not found: {root}"
    lines: list[str] = [f"{root.name}/"]
    max_depth = max(1, min(5, int(max_depth or 3)))

    def walk(cur: Path, depth: int):
        if depth > max_depth or len(lines) >= 120:
            return
        try:
            items = sorted(cur.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
        except Exception:
            return
        indent = "  " * depth
        for item in items:
            if item.name in _SKIP or (item.name.startswith(".") and item.name not in (".bb", ".claude")):
                continue
            if deny_fn and deny_fn(str(item)):
                continue
            if item.is_dir():
                lines.append(f"{indent}{item.name}/")
                walk(item, depth + 1)
            else:
                syms = _extract_symbols(item)
                tag = f"  [{', '.join(syms)}]" if syms else ""
                lines.append(f"{indent}{item.name}{tag}")
            if len(lines) >= 120:
                lines.append("  ... [map capped at 120 entries]")
                return

    walk(root, 1)
    return "\n".join(lines)[:4500]


def auto_repo_context(cwd: Path, home: Path, deny_fn=None) -> str:
    if os.path.normcase(str(cwd)) == os.path.normcase(str(home)):
        return ""
    markers = (".git", "pyproject.toml", "package.json", "Cargo.toml", "go.mod", "requirements.txt")
    has_proj = any((cwd / m).exists() for m in markers) or any(cwd.glob("*.py")) or any(cwd.glob("*.ts"))
    if not has_proj:
        return ""
    return repo_map(str(cwd), max_depth=2, deny_fn=deny_fn)[:2200]


def git_status_diff(directory: str = ".") -> str:
    root = Path(os.path.expanduser(directory or "."))
    chk = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(root), capture_output=True, text=True, timeout=10)
    if chk.returncode != 0:
        return "Not a git repository."
    branch = chk.stdout.strip()
    st = subprocess.run(["git", "status", "-sb"], cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10).stdout.strip()
    lg = subprocess.run(["git", "log", "--oneline", "-n", "5"], cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10).stdout.strip()
    df = subprocess.run(["git", "diff"], cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10).stdout
    dfc = subprocess.run(["git", "diff", "--cached"], cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10).stdout
    out = f"branch: {branch}\n\n[status]\n{st}\n\n[recent commits]\n{lg}\n\n[diff]\n{(dfc + df).strip() or '(clean)'}"
    return out[:8000]


def multi_edit(edits: list[dict], deny_fn, ask_edit: bool, ask_fn, con, esc, colors: dict) -> str:
    import difflib

    if not isinstance(edits, list) or not edits:
        return "Error: edits must be a non-empty list."
    staged: list[tuple[Path, str, str, list[str]]] = []
    pending_texts: dict[Path, str] = {}

    for i, ed in enumerate(edits, 1):
        p_raw = str(ed.get("path", ""))
        if deny_fn(p_raw):
            return f"Blocked: protected path in edit #{i}: {p_raw}"
        fp = Path(os.path.expanduser(p_raw)).resolve()
        if not fp.is_file():
            return f"Error: file not found in edit #{i}: {fp}"
        old_t = str(ed.get("old_text", ""))
        new_t = str(ed.get("new_text", ""))
        if old_t == new_t:
            return f"Error: edit #{i} is a no-op (old_text == new_text)."
        cur = pending_texts.get(fp) or fp.read_text(encoding="utf-8", errors="replace")
        cnt = cur.count(old_t) if old_t else 0
        if cnt != 1:
            return f"Error: edit #{i} in {fp.name} matched {cnt} times (must match once)."
        updated = cur.replace(old_t, new_t, 1)
        diff = list(difflib.unified_diff(old_t.splitlines(True), new_t.splitlines(True), fromfile=fp.name, tofile=fp.name))
        staged.append((fp, cur, updated, diff))
        pending_texts[fp] = updated

    for fp, _, _, diff in staged:
        con.print(f"  [{colors['purple']}]multi-edit>[/] {esc(str(fp))}")
        for ln in diff[:14]:
            ls = ln.rstrip("\n")
            c = colors["green"] if ls.startswith("+") and not ls.startswith("+++") else (colors["red"] if ls.startswith("-") and not ls.startswith("---") else colors["muted"])
            con.print(f"     [{c}]{esc(ls)}[/]")

    if ask_edit and not ask_fn():
        return "User declined multi_edit."

    originals = {fp: fp.read_text(encoding="utf-8", errors="replace") for fp in pending_texts}
    try:
        for fp, new_txt in pending_texts.items():
            fp.write_text(new_txt, encoding="utf-8")
        return f"Applied {len(staged)} edit(s) across {len(pending_texts)} file(s)."
    except Exception as ex:
        for fp, orig in originals.items():
            try:
                fp.write_text(orig, encoding="utf-8")
            except Exception:
                pass
        return f"Error applying multi_edit (rolled back): {ex}"


class TurnSnapshot:
    """Multi-turn in-memory file snapshot stack for instant physical rollbacks on /undo."""
    def __init__(self, max_turns: int = 10):
        self._max_turns = max_turns
        self._stack: list[dict[Path, str | None]] = []

    @property
    def undo_depth(self) -> int:
        return sum(1 for turn in self._stack if turn)

    def begin_turn(self):
        self._stack.append({})
        if len(self._stack) > self._max_turns:
            self._stack.pop(0)

    def capture_before_edit(self, path: Path):
        try:
            if not self._stack:
                self._stack.append({})
            cur = self._stack[-1]
            p = path.resolve()
            if p not in cur:
                cur[p] = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else None
        except Exception:
            pass

    def rollback(self) -> list[str]:
        if not self._stack:
            return []
        turn = self._stack.pop()
        restored = []
        for p, content in turn.items():
            try:
                if content is None:
                    if p.exists():
                        p.unlink()
                        restored.append(f"deleted {p.name}")
                else:
                    p.write_text(content, encoding="utf-8")
                    restored.append(f"restored {p.name}")
            except Exception:
                pass
        return restored

    def commit(self):
        self._stack.clear()


def classify_task_tier(prompt: str, is_plan_mode: bool = False, touches_files: int = 0) -> int:
    """Dynamically assign complexity tier (1: Scout, 2: Builder, 3: Architect)."""
    p = prompt.lower()
    if is_plan_mode or touches_files > 3:
        return 3
    if any(k in p for k in ("architect", "refactor whole", "redesign", "security audit", "complete overhaul", "restructure")):
        return 3
    if any(k in p for k in ("fix", "edit", "implement", "write test", "multi_edit", "debug", "create file", "modify", "patch")):
        return 2
    return 1


def compact_stale_tool_msgs(msgs: list[dict], keep_recent_user_turns: int = 2, max_chars: int = 400) -> list[dict]:
    """Return wire-ready message copies with old (>N turns) large tool outputs trimmed."""
    user_indices = [i for i, m in enumerate(msgs) if m.get("role") == "user"]
    if len(user_indices) <= keep_recent_user_turns:
        return [dict(m) for m in msgs]
    cutoff = user_indices[-keep_recent_user_turns]
    out: list[dict] = []
    for i, m in enumerate(msgs):
        nm = dict(m)
        if i < cutoff and nm.get("role") == "tool":
            content = str(nm.get("content", ""))
            if len(content) > max_chars:
                head = content[:200].rstrip()
                nm["content"] = f"{head}\n... [trimmed old tool output: {len(content)} chars; re-read if needed]"
        out.append(nm)
    return out


_OLLAMA_CACHE = {"t": 0.0, "model": None}


def discover_ollama_model(ttl: float = 60.0) -> str | None:
    """Probe localhost Ollama quickly; return preferred local model or None."""
    now = time.monotonic()
    if now - float(_OLLAMA_CACHE["t"]) < ttl:
        return _OLLAMA_CACHE["model"]
    model_name = None
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=0.3) as r:
            data = json.loads(r.read(65536).decode("utf-8", errors="replace"))
        names = [str(m.get("name", "")).strip() for m in (data.get("models") or []) if m.get("name")]
        if names:
            pref = ("qwen2.5-coder", "qwen3", "deepseek-coder", "codellama", "llama3", "mistral", "gemma")
            model_name = next((n for p in pref for n in names if p in n.lower()), names[0])
    except Exception:
        model_name = None
    _OLLAMA_CACHE["t"] = now
    _OLLAMA_CACHE["model"] = model_name
    return model_name
