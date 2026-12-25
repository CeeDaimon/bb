import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import bb as bb_pkg  # noqa: E402
from bb import express as eb  # noqa: E402
from bb import main as bb  # noqa: E402
from bb import overhaul as oh  # noqa: E402

HOME = Path.home()
BB_DIR = HOME / ".bb"
PKG_DIR = Path(bb_pkg.__file__).parent


def _sub_env() -> dict[str, str]:
    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{SRC_DIR}{os.pathsep}{existing}" if existing else str(SRC_DIR)
    return env

console = Console()


def run_all(live: bool = False) -> bool:
    results: list[tuple[str, bool, str]] = []

    def check(name: str, fn):
        try:
            note = fn() or "ok"
            results.append((name, True, str(note)))
        except Exception as ex:
            results.append((name, False, (str(ex) or type(ex).__name__)[:90]))

    def t_version():
        t0 = time.perf_counter()
        p = subprocess.run([sys.executable, "-m", "bb", "--version"], capture_output=True, text=True, env=_sub_env(), timeout=10)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        assert p.returncode == 0 and "bb 2.1.0" in p.stdout, p.stdout + p.stderr
        return f"{ms} ms ({p.stdout.strip()})"

    def t_faces():
        bf = PKG_DIR / "banner.txt"
        for m in eb.MOODS:
            for tm in (0.1, 3.55, 4.3, 16.2):
                rows = eb.render_face_rows(bf, m, tm)
                assert len(rows) == 14
        return "5 moods x 4 phases"

    def t_lakes():
        for sc in eb.LAKE_SCENES:
            rows = eb.render_lake_rows(60, sc, 2.5)
            assert len(rows) == 14
        return "4 scenes x 14 rows"

    def t_mood_detect():
        assert eb.detect_prompt_mood("you are so cute!") == "blush"
        assert eb.detect_prompt_mood("you are stupid") == "pout"
        assert eb.detect_prompt_mood("check C drive") is None
        return "blush/pout/none"

    def t_key_pools():
        orig = bb.KEY_FILE
        with tempfile.TemporaryDirectory() as td:
            kf = Path(td) / "key"
            kf.write_text("OPENROUTER_API_KEY=k1, k2 # comment\nOPENROUTER_API_KEY_2=k3\nGEMINI_API_KEY=paste-here\n", encoding="utf-8")
            bb.KEY_FILE = kf
            try:
                pools = bb.load_key_pools()
                assert pools["OPENROUTER_API_KEY"] == ["k1", "k2", "k3"], pools
                assert "GEMINI_API_KEY" not in pools
                return "csv + _2 + dedupe"
            finally:
                bb.KEY_FILE = orig

    def t_cooldown_persist():
        orig_cd = bb.CD_FILE
        with tempfile.TemporaryDirectory() as td:
            bb.CD_FILE = Path(td) / "cd.json"
            try:
                bb._cool(("model", "gemini", "test-m", ""), 60)
                bb.COOLDOWN_UNTIL.clear()
                bb._load_cooldowns()
                assert bb._is_cooled(("model", "gemini", "test-m", ""))
                return "saved & reloaded"
            finally:
                bb.CD_FILE = orig_cd
                bb.COOLDOWN_UNTIL.pop(("model", "gemini", "test-m", ""), None)

    def t_deny_paths():
        for p in (HOME / "key", HOME / ".env", Path("C:/proj/.env.prod"), BB_DIR / "bb.py", BB_DIR / "express_bb.py"):
            assert bb.path_is_denied(str(p)), f"missed {p}"
        assert not bb.path_is_denied(str(HOME / "Documents" / "readme.txt"))
        return "key/.env/self blocked"

    def t_cmd_guard():
        assert bb.check_cmd_guard("Format-Volume -DriveLetter D") is not None
        assert bb.check_cmd_guard("Remove-Item C:\\*") is not None
        assert bb.RISKY_EVAL_PATTERNS.search("powershell -enc AAAA") is not None
        assert bb.check_cmd_guard("Get-Date") is None
        return "destructive + enc flagged"

    def t_file_tools():
        with tempfile.TemporaryDirectory() as td:
            fp = Path(td) / "a.py"
            assert "Wrote" in bb.exec_tool("write_file", {"path": str(fp), "content": "x = 1\nx = 1\n"}, "auto", False)
            assert "x = 1" in bb.exec_tool("read_file", {"path": str(fp)}, "auto", False)
            assert "identical" in bb.exec_tool("edit_file", {"path": str(fp), "old_text": "x = 1", "new_text": "x = 1"}, "auto", False)
            assert "matches 2" in bb.exec_tool("edit_file", {"path": str(fp), "old_text": "x = 1", "new_text": "x = 2"}, "auto", False)
            fp.write_text("x = 1\ny = 2\n", encoding="utf-8")
            assert "Edited" in bb.exec_tool("edit_file", {"path": str(fp), "old_text": "y = 2", "new_text": "y = 3"}, "auto", False)
            assert "Closest" in bb.exec_tool("edit_file", {"path": str(fp), "old_text": "y = 99", "new_text": "y = 4"}, "auto", False)
            return "write/read/edit/hints"

    def t_search_grep():
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "hi.py").write_text("def magic_fn():\n    return 42\n", encoding="utf-8")
            (Path(td) / "bin.dat").write_bytes(b"\x00\x01magic_fn")
            g = bb.exec_tool("grep_content", {"directory": td, "pattern": "magic_fn"}, "auto", False)
            s = bb.exec_tool("search_files", {"directory": td, "pattern": "*.py"}, "auto", False)
            assert "hi.py:1:" in g and "bin.dat" not in g and "hi.py" in s
            return "grep + binary skip + glob"

    def t_plan_mode():
        with tempfile.TemporaryDirectory() as td:
            fp = Path(td) / "x.txt"
            r1 = bb.exec_tool("write_file", {"path": str(fp), "content": "hi"}, "plan", False)
            r2 = bb.exec_tool("run_powershell", {"command": "echo hi"}, "plan", False)
            assert "Blocked in plan mode" in r1 and "Blocked in plan mode" in r2 and not fp.exists()
            return "read-only enforced"

    def t_ssrf():
        for bad in ("http://127.0.0.1:8000", "http://169.254.169.254/latest", "file:///C:/Windows/win.ini"):
            assert "Blocked" in oh.web_fetch(bad), bad
        return "localhost/metadata/file blocked"

    def t_hooks():
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            hook_py = tdp / "blk.py"
            hook_py.write_text("import sys; sys.stderr.write('no rm'); sys.exit(2)\n", encoding="utf-8")
            (tdp / "hooks.json").write_text(
                json.dumps({"PreToolUse": [{"matcher": "run_powershell", "command": f'"{sys.executable}" "{hook_py}"'}]}),
                encoding="utf-8",
            )
            ok, msg = oh.run_hooks("PreToolUse", "run_powershell", {"command": "dir"}, tdp)
            assert not ok and "no rm" in msg
            return "PreToolUse exit-2 blocks"

    def t_memory_cmds():
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            oh.remember_note(tdp, tdp, "prefer pytest")
            txt, _ = oh.load_auto_memory(tdp, tdp)
            assert "prefer pytest" in txt
            cc_dir = tdp / ".claude" / "commands"
            cc_dir.mkdir(parents=True)
            (cc_dir / "greet.md").write_text("Say hi to $ARGUMENTS", encoding="utf-8")
            cmds = oh.load_all_commands(tdp, tdp, bb.BUILTIN_SKILLS)
            assert "greet" in cmds and "$ARGUMENTS" in cmds["greet"]
            return "MEMORY.md + .claude/commands"

    def t_init_diff_doctor():
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            (tdp / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
            assert "Created" in oh.cmd_init(tdp) and (tdp / "BB.md").is_file()
            oh.cmd_doctor(BB_DIR, bb.load_key_pools(), {}, console, {"blue": "blue", "green": "green", "red": "red"})
            return "BB.md + doctor"

    def t_live_api():
        p = subprocess.run([sys.executable, "-m", "bb", "Reply with only the word OK."], capture_output=True, text=True, env=_sub_env(), timeout=35)
        assert p.returncode == 0 and "OK" in p.stdout, p.stdout + p.stderr
        return "live reply OK"

    def t_confirm_modes():
        import builtins
        st = {"turn_confirm": None}
        orig_in = builtins.input
        try:
            builtins.input = lambda _="": ""
            assert bb.ask_allow(None, default_yes=True, state=st) is True
            assert bb.ask_allow(None, default_yes=False, state=st) is False
            builtins.input = lambda _="": "n"
            assert bb.ask_allow(None, default_yes=True, state=st) is False
            builtins.input = lambda _="": "y*"
            assert bb.ask_allow(None, default_yes=True, state=st) is True
            builtins.input = lambda _="": (_ for _ in ()).throw(AssertionError("should not prompt after y*"))
            assert bb.ask_allow(None, default_yes=True, state=st) is True
            st["turn_confirm"] = None
            builtins.input = lambda _="": "n*"
            assert bb.ask_allow(None, default_yes=True, state=st) is False
            builtins.input = lambda _="": (_ for _ in ()).throw(AssertionError("should not prompt after n*"))
            assert bb.ask_allow(None, default_yes=True, state=st) is False
            return "Y default + y* + n*"
        finally:
            builtins.input = orig_in

    def t_repo_map_symbols():
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "mod.py").write_text("class Engine:\n    pass\ndef run_fast():\n    return 1\n", encoding="utf-8")
            mp = oh.repo_map(td, 2, bb.path_is_denied)
            assert "Engine" in mp and "run_fast" in mp, mp
            return "tree + Python symbols"

    def t_multi_edit():
        with tempfile.TemporaryDirectory() as td:
            f1 = Path(td) / "f1.py"
            f2 = Path(td) / "f2.py"
            f1.write_text("a = 1\nb = 2\n", encoding="utf-8")
            f2.write_text("c = 3\n", encoding="utf-8")
            con, esc = bb._ensure_ui()
            res = oh.multi_edit(
                [
                    {"path": str(f1), "old_text": "a = 1", "new_text": "a = 10"},
                    {"path": str(f2), "old_text": "c = 3", "new_text": "c = 30"},
                ],
                bb.path_is_denied, False, lambda: True, con, esc,
                {"green": "green", "red": "red", "purple": "magenta", "muted": "dim"},
            )
            assert "Applied 2" in res and "a = 10" in f1.read_text() and "c = 30" in f2.read_text(), res
            return "atomic 2-file edit"

    def t_sanitize_orphans():
        msgs = [
            {"role": "system", "content": "s"},
            {"role": "user", "content": "hi"},
            {"role": "assistant", "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "read_file", "arguments": "{}"}}]},
        ]
        clean = bb.sanitize_messages(msgs)
        assert len(clean) == 2 and clean[-1]["role"] == "user", clean
        return "orphan tool_calls cleaned"

    def t_model_aware_rotation():
        orig = bb.KEY_FILE
        with tempfile.TemporaryDirectory() as td:
            kf = Path(td) / "key"
            kf.write_text("GEMINI_API_KEY=gk1,gk2\n", encoding="utf-8")
            bb.KEY_FILE = kf
            bb.KEY_IDX["GEMINI_API_KEY"] = 0
            try:
                bb._cool(("model", "gemini", "gemini-helium", "gk1"), 60)
                rot = bb.rotate_key("gemini", set(), model_id="gemini-helium")
                assert rot and rot[0] == "gk2", rot
                return "skips model-cooled key"
            finally:
                bb.KEY_FILE = orig
                bb.COOLDOWN_UNTIL.pop(("model", "gemini", "gemini-helium", "gk1"), None)

    def t_tier_classifier():
        assert oh.classify_task_tier("what is 2+2") == 1
        assert oh.classify_task_tier("grep for magic in src") == 1
        assert oh.classify_task_tier("fix the discount bug in pricing.py") == 2
        assert oh.classify_task_tier("architect and refactor the entire system", is_plan_mode=True) == 3
        return "T1 (Scout), T2 (Build), T3 (Arch)"

    def t_snapshot_rollback():
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "app.py"
            f.write_text("orig = 1", encoding="utf-8")
            snap = oh.TurnSnapshot()
            snap.capture_before_edit(f)
            f.write_text("corrupted = 2", encoding="utf-8")
            reverted = snap.rollback()
            assert "restored app.py" in reverted and "orig = 1" in f.read_text()
            return "physical file rollback OK"

    def t_round_robin_balancer():
        orig_kf = bb.KEY_FILE
        with tempfile.TemporaryDirectory() as td:
            kf = Path(td) / "key"
            kf.write_text("GEMINI_API_KEY=k1,k2,k3", encoding="utf-8")
            bb.KEY_FILE = kf
            bb.KEY_IDX["GEMINI_API_KEY"] = 0
            try:
                pick1 = bb.pick_best_key("gemini")
                pick2 = bb.pick_best_key("gemini")
                assert pick1 != pick2, (pick1, pick2)
                return "k1 -> k2 round-robin"
            finally:
                bb.KEY_FILE = orig_kf

    def t_stale_tool_trim():
        big = "X" * 2000
        msgs = [
            {"role": "system", "content": "sys"},
            {"role": "user", "content": "turn 1"},
            {"role": "tool", "tool_call_id": "t1", "name": "read_file", "content": big},
            {"role": "user", "content": "turn 2"},
            {"role": "tool", "tool_call_id": "t2", "name": "read_file", "content": big},
            {"role": "user", "content": "turn 3"},
            {"role": "tool", "tool_call_id": "t3", "name": "read_file", "content": big},
        ]
        wire = oh.compact_stale_tool_msgs(msgs, keep_recent_user_turns=2, max_chars=400)
        assert len(wire[2]["content"]) < 400 and "trimmed old tool output" in wire[2]["content"]
        assert wire[4]["content"] == big and wire[6]["content"] == big
        assert msgs[2]["content"] == big
        return "old trimmed, recent intact"

    def t_tier_routing_order():
        assert bb.MODEL_TIERS[1][0] == "flash"
        assert bb.MODEL_TIERS[3][0] == "gemini"
        assert "groq" in bb.ALIASES
        return "T1=flash/groq, T3=gemini"

    def t_multi_turn_undo():
        with tempfile.TemporaryDirectory() as td:
            f1 = Path(td) / "f1.py"
            f2 = Path(td) / "f2.py"
            f1.write_text("v1", encoding="utf-8")
            f2.write_text("v1", encoding="utf-8")
            snap = oh.TurnSnapshot()
            snap.begin_turn()
            snap.capture_before_edit(f1)
            f1.write_text("v2", encoding="utf-8")
            snap.begin_turn()  # turn 2: no edits
            snap.begin_turn()  # turn 3: edits f2
            snap.capture_before_edit(f2)
            f2.write_text("v2", encoding="utf-8")
            assert snap.undo_depth == 2
            assert "restored f2.py" in snap.rollback()
            assert snap.rollback() == []  # turn 2 had no edits
            assert "restored f1.py" in snap.rollback()
            assert f1.read_text() == "v1" and f2.read_text() == "v1"
            return "2-turn LIFO stack OK"

    def t_ollama_discovery():
        oh._OLLAMA_CACHE["t"] = 0.0
        res = oh.discover_ollama_model(ttl=0.0)
        assert res is None or isinstance(res, str)
        return f"probe -> {res or 'offline'}"

    def t_term_status():
        eb.set_term_status("bb test", busy=True)
        eb.set_term_status("bb test", busy=False)
        return "OSC helper safe"

    suite = [
        ("01 Startup (--version)", t_version),
        ("02 Portrait 5 moods + blinks", t_faces),
        ("03 Braille lake 4 scenes", t_lakes),
        ("04 Auto mood detect (blush/pout)", t_mood_detect),
        ("05 Multi-key CSV/numbered pools", t_key_pools),
        ("06 Cooldown persistence", t_cooldown_persist),
        ("07 Protected paths / .env / self", t_deny_paths),
        ("08 Command guard + encoded flag", t_cmd_guard),
        ("09 Write/read/edit + fuzzy hints", t_file_tools),
        ("10 Grep regex + binary skip + glob", t_search_grep),
        ("11 Plan mode read-only block", t_plan_mode),
        ("12 Web fetch SSRF block", t_ssrf),
        ("13 PreToolUse hook exit-2", t_hooks),
        ("14 Auto-memory + .claude/commands", t_memory_cmds),
        ("15 /init BB.md + /doctor", t_init_diff_doctor),
        ("16 Confirm [Y/n | y* | n*]", t_confirm_modes),
        ("17 Repo map + symbols", t_repo_map_symbols),
        ("18 Atomic multi_edit", t_multi_edit),
        ("19 Sanitize orphan tool_calls", t_sanitize_orphans),
        ("20 Model-aware key rotation", t_model_aware_rotation),
        ("21 Semantic Task-Tiering", t_tier_classifier),
        ("22 File Snapshot Rollback", t_snapshot_rollback),
        ("23 Multi-Key Round-Robin", t_round_robin_balancer),
        ("24 Stale tool-output folding", t_stale_tool_trim),
        ("25 Scout-first tier routing", t_tier_routing_order),
        ("26 Multi-turn /undo stack", t_multi_turn_undo),
        ("27 Ollama fallback discovery", t_ollama_discovery),
        ("28 Terminal OSC status helper", t_term_status),
    ]
    if live:
        suite.append(("16 Live LLM 1-shot reply", t_live_api))

    for name, fn in suite:
        check(name, fn)

    tb = Table(title="bb v2.1.0 Feature Test Suite", border_style="#565f89")
    tb.add_column("Feature", style="#c0caf5")
    tb.add_column("Status", justify="center")
    tb.add_column("Detail", style="#565f89")
    passed = 0
    for name, ok, note in results:
        passed += int(ok)
        tb.add_row(name, "[#9ece6a]PASS[/]" if ok else "[#f7768e]FAIL[/]", note)
    console.print(tb)
    console.print(f"\n[bold]Passed {passed}/{len(results)}[/]")
    return passed == len(results)


def test_suite():
    assert run_all(live=False)


if __name__ == "__main__":
    ok = run_all(live="--live" in sys.argv[1:])
    raise SystemExit(0 if ok else 1)