import sys

# Ultra-fast CLI version path before ANY heavy imports
if len(sys.argv) == 2 and sys.argv[1] in ("--version", "-v"):
    print("bb 2.2.0")
    raise SystemExit(0)

import os
import re
import threading
import time
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

HOME = Path.home()
APP_DIR = HOME / ".bb"
KEY_FILE = HOME / "key"
BANNER_FILE = Path(__file__).parent / "banner.txt"
HISTORY_FILE = APP_DIR / "history.txt"
SESSIONS_DIR = APP_DIR / "sessions"
LAST_SESSION = SESSIONS_DIR / "last.json"
SKILLS_DIR = APP_DIR / "skills"
    

from . import __version__  # noqa: E402
from . import overhaul as _oh  # noqa: E402
from .express import (  # noqa: E402
    TERM_LOCK,
    _enable_win_vt,
    BannerAnim,
    current_mood,
    detect_prompt_mood,
    draw_banner_scene,
    set_mood,
    set_term_status,
)

# Tokyo Night text palette (no background override -> keeps Windows Terminal default)
TN_BLUE = "#7aa2f7"
TN_TEXT = "#c0caf5"
TN_MUTED = "#565f89"
TN_GREEN = "#9ece6a"
TN_RED = "#f7768e"
TN_YELLOW = "#e0af68"
TN_PURPLE = "#bb9af7"
TN_CYAN = "#7dcfff"

ALIASES = {
    "gemini": "gemini:gemini-helium",
    "hydrogen": "gemini:gemini-4-hydrogen",
    "flash": "gemini:gemini-3.8-flash",
    "groq": "groq:llama-3.3-70b-versatile",
    "free": "openrouter/free",
    "glm": "z-ai/glm-5.3:free",
    "nemo": "nvidia/nemotron-3-ultra-550b-a55b:free",
    "gemma": "google/gemma-4-31b-it:free",
    "flint": "recursive/flint-v1.1:free",
    "deepseek": "deepseek/deepseek-v4.1-flash-1214",
}

DEFAULT_MODEL = "openrouter/free"
FALLBACK_MODELS = ["hydrogen", "flash", "gemini", "glm", "gemma", "free", "groq"]

MODEL_TIERS = {
    1: ["flash", "groq", "hydrogen", "free", "gemini"],
    2: ["hydrogen", "gemini", "glm", "free", "flash"],
    3: ["gemini", "hydrogen", "deepseek", "glm", "free"],
}
TIER_LABELS = {1: "T1:Scout", 2: "T2:Build", 3: "T3:Arch"}
SNAPSHOT = _oh.TurnSnapshot()

PROVIDER_KEY_ENV = {
    "openrouter": "OPENROUTER_API_KEY",
    "gemini": "GEMINI_API_KEY",
    "openai": "OPENAI_API_KEY",
    "groq": "GROQ_API_KEY",
    "deepseek": "DEEPSEEK_API_KEY",
}

CONTEXT_LIMITS = {
    "gemini-helium": 1_000_000,
    "gemini-4-hydrogen": 1_000_000,
    "gemini-3.8-flash": 1_000_000,
    "glm-5.3": 1_000_000,
    "nemotron-3-ultra": 1_000_000,
}

MODE_ORDER = ["manual", "edits", "plan", "auto"]
MODE_META = {
    "manual": ("manual mode on", TN_MUTED),
    "edits": ("accept edits on", TN_PURPLE),
    "plan": ("plan mode on", TN_CYAN),
    "auto": ("auto mode on", TN_CYAN),
}

SPINNER_FRAMES = ["\u00b7", "\u2722", "\u2733", "\u2217", "\u273b", "\u273d", "\u273b", "\u2217", "\u2733", "\u2722"]
SPINNER_COLORS = [
    "\x1b[38;2;122;162;247m",
    "\x1b[38;2;125;207;255m",
    "\x1b[38;2;187;154;247m",
]
SPINNER_VERBS = [
    "Accomplishing", "Actualizing", "Architecting", "Baking", "Beaming",
    "Beboppin'", "Befuddling", "Billowing", "Blanching", "Bloviating",
    "Boogieing", "Boondoggling", "Booping", "Bootstrapping", "Brewing",
    "Burrowing", "Calculating", "Canoodling", "Caramelizing", "Cascading",
    "Catapulting", "Cerebrating", "Channeling", "Choreographing", "Churning",
    "Coalescing", "Cogitating", "Combobulating", "Composing", "Computing",
    "Concocting", "Contemplating", "Cooking", "Crafting", "Crunching",
    "Crystallizing", "Cultivating", "Deciphering", "Deliberating", "Dilly-dallying",
    "Discombobulating", "Doodling", "Drizzling", "Elucidating", "Embellishing",
    "Enchanting", "Fermenting", "Fiddle-faddling", "Finagling", "Flamb\u00e9ing",
    "Flibbertigibbeting", "Flummoxing", "Fluttering", "Forging", "Frolicking",
    "Frosting", "Gallivanting", "Galloping", "Garnishing", "Germinating",
    "Gitifying", "Grooving", "Gusting", "Harmonizing", "Hatching", "Herding",
    "Honking", "Hullaballooing", "Hyperspacing", "Ideating", "Improvising",
    "Incubating", "Infusing", "Ionizing", "Jitterbugging", "Julienning",
    "Kneading", "Leavening", "Levitating", "Lollygagging", "Manifesting",
    "Marinating", "Meandering", "Metamorphosing", "Misting", "Moonwalking",
    "Moseying", "Mulling", "Musing", "Mustering", "Nebulizing", "Nesting",
    "Newspapering", "Noodling", "Nucleating", "Orbiting", "Orchestrating",
    "Osmosing", "Perambulating", "Percolating", "Philosophising", "Photosynthesizing",
    "Pollinating", "Pondering", "Pontificating", "Pouncing", "Prestidigitating",
    "Proofing", "Puttering", "Quantumizing", "Razzle-dazzling", "Razzmatazzing",
    "Recombobulating", "Reticulating", "Roosting", "Ruminating", "Saut\u00e9ing",
    "Scampering", "Schlepping", "Scurrying", "Shenaniganing", "Shimmying",
    "Simmering", "Skedaddling", "Slithering", "Smooshing", "Sock-hopping",
    "Spelunking", "Sprouting", "Stewing", "Sublimating", "Swirling", "Swooping",
    "Symbioting", "Synthesizing", "Tempering", "Thinking", "Tinkering",
    "Tomfoolering", "Topsy-turvying", "Transfiguring", "Transmuting", "Undulating",
    "Unfurling", "Unravelling", "Vibing", "Waddling", "Wandering", "Warping",
    "Whatchamacalliting", "Whirlpooling", "Whirring", "Whisking", "Wibbling",
    "Working", "Wrangling", "Zesting", "Zigzagging",
    "Defying gravity", "Going zero-G", "Slipping into orbit", "Firing tiny thrusters",
    "Floating up the answer", "Checking the gravity well", "Unbolting gravity",
    "Drifting past Mars", "Slingshotting around the moon", "Calibrating anti-gravity",
    "Weightlessly reasoning", "Hovering over the fix", "Bending spacetime slightly",
    "Boarding the mothership", "Fueling the warp drive", "Tossing ideas into orbit",
    "Dropping the anchor upward", "Astral-projecting into RAM", "Catching stray stardust",
    "Floating between dimensions",
    "Hold on, thinking", "One sec, cooking", "Connecting the dots",
    "Poking the brain cells", "Warming up the hamster wheel", "Checking the vibe",
    "Sorting the chaos", "Following a hunch", "Chasing a stray idea",
    "Sharpening the pencil", "Reading between the lines", "Making it look easy",
    "Spinning up neurons", "Quietly overthinking this", "Rolling the mental dice",
    "Brewing a fresh cup", "Flipping through mental tabs", "Looking under the hood",
    "Whispering to the CPU", "Double-checking the math", "Dusting off the cobwebs",
    "Sweeping the corner cases", "Stitching words together", "Giving it a second look",
    "Aligning the pixels", "Booping the logic into place", "Herding stray semicolons",
]

BASE_SYSTEM_PROMPT = (
    "You are bb, my personal Windows PC assistant (PowerShell, drives C:, D:, E:).\n"
    "- Talk casual and direct. No corporate fluff, no filler, no lecturing.\n"
    "- Keep answers tight and practical. Skip restating the obvious.\n"
    "- Use run_powershell for Windows inspection, files, apps (winget), processes, disk space, and scripts.\n"
    "- Prefer read_file/edit_file/write_file/search_files/grep_content for files.\n"
    "- Never read, print, or leak API keys, passwords, browser profiles, or credentials.\n"
    "- Explain briefly before deleting files, uninstalling apps, editing the registry, or touching system folders.\n"
    "- When editing code: map repo once with repo_map if unfamiliar, edit cleanly (multi_edit for multi-hunk), verify tests once, and reply concisely.\n"
    "- For Git tasks (status, diff, commit, branch, review): inspect via git_status_diff first and confirm before commit/push/reset.\n"
    "- You have slash commands: /plan, /init, /memory, /diff, /review, /commit, /explain, /test, /fix, /tasks, /hooks, /context, /doctor, /face, /lake, /model, /keys."
)

BUILTIN_SKILLS = {
    "syshealth": (
        "Run a read-only PowerShell health audit and summarize clearly in a short table: "
        "1) OS version, uptime, CPU load, RAM used/total. "
        "2) Free/total GB on C:, D:, and E:. "
        "3) Top 5 processes by CPU and top 5 by RAM. "
        "4) Critical/Error System & Application events in last 24h (top 10). "
        "5) Windows Defender real-time status and pending reboot. Don't change anything."
    ),
    "diskclean": (
        "Run a read-only PowerShell disk audit: "
        "1) Size of $env:TEMP, Downloads, and Recycle Bin. "
        "2) Top 15 largest files (>500MB) across $HOME, D:\\, and E:\\ (skip C:\\Windows). "
        "3) Ranked list of safe cleanups with estimated GB saved. Don't delete anything."
    ),
    "apps": (
        "Run read-only PowerShell checks: winget upgrade, startup items (Run keys & Startup folders), "
        "and running non-Microsoft services. Flag anything outdated or worth disabling. Don't modify anything."
    ),
    "netcheck": (
        "Run read-only PowerShell checks: active adapters/IP/DNS, ping 1.1.1.1, DNS lookup google.com, "
        "listening TCP ports with process names, and firewall profiles. Highlight anything broken."
    ),
    "ports": (
        "Run a read-only PowerShell command listing listening TCP ports, local address, PID, and process name "
        "in a clean sorted table. Flag anything unusual. Don't kill anything."
    ),
    "startup": (
        "Run read-only PowerShell checks on HKCU/HKLM Run keys and Startup folders. Show a short table "
        "and note what's safe to disable. Don't modify anything."
    ),
}

BLOCKED_CMD_PATTERNS = [
    (r"\b(Format-Volume|Clear-Disk|Initialize-Disk|Remove-Partition|diskpart)\b", "Disk/partition destruction"),
    (r"\bformat(\.com)?\s+[a-z]:", "Drive format command"),
    (r"\b(Remove-Item|rm|del|rd|rmdir)\b.*(\s|[\"'])[c-e]:\\?([\"']|\s|$|\*)", "Deleting from drive root"),
    (r"\b(Remove-Item|rm|del|rd|rmdir)\b.*\\Windows\\System32", "Deleting inside System32"),
    (r"\bSet-MpPreference\b.*-DisableRealtimeMonitoring", "Disabling Windows Defender"),
    (r"\bvssadmin\b.*delete\s+shadows", "Deleting shadow copies"),
    (r"\bbcdedit\b.*/delete", "Modifying boot config"),
    (r"\breg(\.exe)?\s+delete\s+HKLM\\", "Deleting HKLM registry key"),
    (r"OPENROUTER_API_KEY|ANTHROPIC_AUTH_TOKEN|GEMINI_API_KEY|OPENAI_API_KEY|\\key\b|/key\b", "Possible API key access"),
]

# High-risk obfuscation/eval patterns: force manual confirmation even in 'auto' mode
RISKY_EVAL_PATTERNS = re.compile(
    r"(-EncodedCommand\b|-enc\b|-ec\b|FromBase64String|Invoke-Expression|\biex\b|Invoke-WebRequest.*\|.*iex|\birm\b.*\|)",
    re.IGNORECASE,
)

# Protected paths (includes self-protection for bb, $PROFILE, and credential files)
DENIED_PATHS = [
    HOME / "key",
    HOME / ".ssh",
    HOME / ".aws",
    HOME / ".azure",
    HOME / ".git-credentials",
    HOME / ".npmrc",
    HOME / ".pypirc",
    APP_DIR / "bb.py",
    APP_DIR / "express_bb.py",
    *(
        [Path(__file__).parent]
        if "site-packages" in os.path.normcase(str(Path(__file__).parent))
        else []
    ),
    APP_DIR / "skills",
    HOME / "Documents" / "WindowsPowerShell",
    HOME / "Documents" / "PowerShell",
    HOME / "AppData" / "Local" / "Google" / "Chrome",
    HOME / "AppData" / "Local" / "Microsoft" / "Edge",
    HOME / "AppData" / "Roaming" / "Mozilla" / "Firefox",
    HOME / "AppData" / "Local" / "BraveSoftware",
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", "$Recycle.Bin"}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_powershell",
            "description": "Execute a PowerShell command on Windows (C:, D:, E: accessible).",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string", "description": "PowerShell command to run"}},
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a text file with optional 1-based line range.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "start_line": {"type": "integer"},
                    "end_line": {"type": "integer"},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Create or overwrite a text file.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": "Replace exact unique text inside a file (fails loudly on ambiguity or missing match).",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "old_text": {"type": "string"},
                    "new_text": {"type": "string"},
                },
                "required": ["path", "old_text", "new_text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_files",
            "description": "Search for filenames matching a glob pattern inside a folder.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string"},
                    "pattern": {"type": "string", "description": "Glob pattern like *.py or *report*"},
                },
                "required": ["directory", "pattern"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "grep_content",
            "description": "Search text/regex inside files recursively (skips binaries & sensitive paths).",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string"},
                    "pattern": {"type": "string", "description": "Regex or plain text to search for"},
                    "file_glob": {"type": "string", "description": "Optional filename filter like *.py"},
                },
                "required": ["directory", "pattern"],
            },
        },
    },
]

TOOLS = TOOLS + _oh.OVERHAUL_TOOLS
SUBAGENT_LOG: list[dict] = []

KEY_IDX: dict[str, int] = {}
COOLDOWN_UNTIL: dict[tuple, float] = {}

console = None
_escape = None


def _ensure_ui():
    global console, _escape
    if console is not None:
        return console, _escape
    from rich.console import Console
    from rich.markup import escape
    from rich.theme import Theme

    _escape = escape
    console = Console(
        theme=Theme(
            {
                "info": TN_BLUE,
                "ok": TN_GREEN,
                "warn": TN_YELLOW,
                "err": TN_RED,
                "muted": TN_MUTED,
                "accent": TN_PURPLE,
                "cyan": TN_CYAN,
            }
        )
    )
    return console, _escape


def _is_cooled(key: tuple) -> bool:
    exp = COOLDOWN_UNTIL.get(key, 0.0)
    if exp <= 0:
        return False
    if time.monotonic() >= exp:
        COOLDOWN_UNTIL.pop(key, None)
        return False
    return True


CD_FILE = APP_DIR / "cooldowns.json"


def _load_cooldowns():
    import json
    if not CD_FILE.is_file():
        return
    try:
        now_w = time.time()
        now_m = time.monotonic()
        for k_list, wall_exp in json.loads(CD_FILE.read_text(encoding="utf-8")):
            rem = float(wall_exp) - now_w
            if rem > 1.0:
                COOLDOWN_UNTIL[tuple(k_list)] = now_m + rem
    except Exception:
        pass


def _cool(key: tuple, seconds: float):
    import json
    COOLDOWN_UNTIL[key] = max(COOLDOWN_UNTIL.get(key, 0.0), time.monotonic() + seconds)
    try:
        now_m = time.monotonic()
        now_w = time.time()
        dump = [[list(k), now_w + (exp - now_m)] for k, exp in COOLDOWN_UNTIL.items() if exp > now_m]
        APP_DIR.mkdir(parents=True, exist_ok=True)
        CD_FILE.write_text(json.dumps(dump), encoding="utf-8")
    except Exception:
        pass


class ClaudeSpinner:
    def __init__(self):
        import random

        self._stop = threading.Event()
        self._thread = None
        self._last_len = 0
        self._lock = threading.Lock()
        self.verb = random.choice(SPINNER_VERBS)

    def _run(self):
        import random

        i = 0
        while not self._stop.is_set():
            if i > 0 and i % 38 == 0:
                self.verb = random.choice(SPINNER_VERBS)
            glyph = SPINNER_FRAMES[i % len(SPINNER_FRAMES)]
            color = SPINNER_COLORS[(i // 2) % len(SPINNER_COLORS)]
            dots = "." * ((i // 3) % 4)
            plain = f"{glyph} {self.verb}{dots}"
            with self._lock:
                if self._stop.is_set():
                    break
                pad = max(0, self._last_len - len(plain))
                with TERM_LOCK:
                    sys.stdout.write(f"\r{color}{plain}\x1b[0m" + (" " * pad))
                    sys.stdout.flush()
                self._last_len = len(plain)
            i += 1
            self._stop.wait(0.11)

    def start(self):
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def stop(self):
        with self._lock:
            already = self._stop.is_set()
            self._stop.set()
            if not already and self._last_len > 0:
                with TERM_LOCK:
                    sys.stdout.write("\r" + (" " * (self._last_len + 2)) + "\r")
                    sys.stdout.flush()
                self._last_len = 0
        if self._thread and self._thread is not threading.current_thread():
            self._thread.join(timeout=0.3)


def is_admin() -> bool:
    import ctypes

    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def load_key_pools() -> dict[str, list[str]]:
    pools: dict[str, list[str]] = {}
    if KEY_FILE.exists():
        for line in KEY_FILE.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
            line = line.split("#", 1)[0]
            m = re.match(r"^\s*([A-Za-z_]\w*)\s*=\s*(.+?)\s*$", line)
            if m:
                raw_name = m.group(1)
                base = re.sub(r"_\d+$", "", raw_name)
                bucket = pools.setdefault(base, [])
                for part in m.group(2).split(","):
                    val = part.strip().strip('"').strip("'").strip().lstrip("\ufeff")
                    if not val or val.startswith("paste-"):
                        continue
                    if val not in bucket:
                        bucket.append(val)
    return {k: v for k, v in pools.items() if v}


def load_keys() -> dict[str, str]:
    pools = load_key_pools()
    return {base: bucket[KEY_IDX.get(base, 0) % len(bucket)] for base, bucket in pools.items() if bucket}


def rotate_key(provider: str, tried_slots: set[tuple[str, str, int]] | None = None, target_idx: int | None = None, model_id: str = ""): 
    base = PROVIDER_KEY_ENV.get(provider)
    if not base:
        return None
    bucket = load_key_pools().get(base, [])
    if not bucket:
        return None
    cur = KEY_IDX.get(base, 0) % len(bucket)
    if target_idx is not None:
        ni = target_idx % len(bucket)
        KEY_IDX[base] = ni
        return (bucket[ni], ni, len(bucket))
    if tried_slots is not None:
        tried_slots.add((provider, model_id, cur))
    if len(bucket) <= 1:
        return None
    for pass_cooled in (False, True):
        for step in range(1, len(bucket)):
            ni = (cur + step) % len(bucket)
            if tried_slots is not None and (provider, model_id, ni) in tried_slots:
                continue
            if not pass_cooled and (_is_cooled(("key", provider, bucket[ni])) or (model_id and _is_cooled(("model", provider, model_id, bucket[ni])))):
                continue
            KEY_IDX[base] = ni
            return (bucket[ni], ni, len(bucket))
    return None


def pick_best_key(provider: str, model_id: str = "") -> str:
    base = PROVIDER_KEY_ENV.get(provider)
    if not base:
        return "ollama" if provider == "ollama" else ""
    bucket = load_key_pools().get(base, [])
    if not bucket:
        return os.environ.get(base, "")
    live_indices = [
        i for i, k in enumerate(bucket)
        if not (_is_cooled(("key", provider, k)) or (model_id and _is_cooled(("model", provider, model_id, k))))
    ]
    if not live_indices:
        return bucket[KEY_IDX.get(base, 0) % len(bucket)]
    cur = KEY_IDX.get(base, 0)
    next_slot = live_indices[(cur + 1) % len(live_indices)]
    KEY_IDX[base] = next_slot
    return bucket[next_slot]

def _legacy_pick_best_key(provider: str) -> str:
    base = PROVIDER_KEY_ENV.get(provider)
    if not base:
        return "ollama" if provider == "ollama" else ""
    bucket = load_key_pools().get(base, [])
    if not bucket:
        return os.environ.get(base, "")
    cur = KEY_IDX.get(base, 0) % len(bucket)
    if not _is_cooled(("key", provider, bucket[cur])):
        return bucket[cur]
    for step in range(1, len(bucket)):
        ni = (cur + step) % len(bucket)
        if not _is_cooled(("key", provider, bucket[ni])):
            KEY_IDX[base] = ni
            return bucket[ni]
    return bucket[cur]


def resolve_provider(model_spec: str, keys: dict[str, str]) -> tuple[str, str, str, str]:
    spec = ALIASES.get(model_spec.strip().lower(), model_spec.strip())
    if spec.startswith("ollama:"):
        return ("ollama", "http://localhost:11434/v1", "ollama", spec.split(":", 1)[1])
    if spec.startswith("gemini:"):
        return (
            "gemini",
            "https://generativelanguage.googleapis.com/v1beta/openai/",
            keys.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY", ""),
            spec.split(":", 1)[1],
        )
    if spec.startswith("openai:"):
        return (
            "openai",
            "https://api.openai.com/v1",
            keys.get("OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY", ""),
            spec.split(":", 1)[1],
        )
    if spec.startswith("groq:"):
        return (
            "groq",
            "https://api.groq.com/openai/v1",
            keys.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY", ""),
            spec.split(":", 1)[1],
        )
    if spec.startswith("ds:"):
        return (
            "deepseek",
            "https://api.deepseek.com",
            keys.get("DEEPSEEK_API_KEY") or os.environ.get("DEEPSEEK_API_KEY", ""),
            spec.split(":", 1)[1],
        )
    return (
        "openrouter",
        "https://openrouter.ai/api/v1",
        keys.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_API_KEY", ""),
        spec,
    )


def get_context_limit(model_id: str) -> int:
    ml = model_id.lower()
    for prefix, limit in CONTEXT_LIMITS.items():
        if prefix in ml:
            return limit
    return 128_000


def fmt_tok(n: float) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}k"
    return str(int(round(n)))


def short(s: str, limit: int = 80) -> str:
    s = s.replace("\r", " ").replace("\n", " ").strip()
    return s if len(s) <= limit else s[: limit - 3] + "..."


def path_is_denied(raw_path: str) -> bool:
    """Resolve symlinks/NTFS junctions + block credential/.env/self-modification targets."""
    try:
        clean = raw_path.split(":", 2)[0] if (len(raw_path) > 2 and raw_path[1] != ":" and ":" in raw_path) else raw_path
        p_exp = Path(os.path.expanduser(clean))
        try:
            target = Path(os.path.normcase(str(p_exp.resolve())))
        except Exception:
            target = Path(os.path.normcase(os.path.abspath(str(p_exp))))
    except Exception:
        return True

    # Block .env and .env.* credential files anywhere
    if target.name.lower() == ".env" or target.name.lower().startswith(".env."):
        return True

    for d in DENIED_PATHS:
        try:
            dn = Path(os.path.normcase(str(d.resolve())))
        except Exception:
            dn = Path(os.path.normcase(os.path.abspath(str(d))))
        if target == dn or dn in target.parents:
            return True
    return False


def check_cmd_guard(cmd: str) -> str | None:
    for pattern, reason in BLOCKED_CMD_PATTERNS:
        if re.search(pattern, cmd, flags=re.IGNORECASE):
            return reason
    return None


def sanitize_messages(msgs: list[dict]) -> list[dict]:
    """Ensure every assistant tool_calls message is matched by tool responses (prevents 400 errors)."""
    out: list[dict] = []
    i = 0
    while i < len(msgs):
        m = msgs[i]
        tcs = m.get("tool_calls") if m.get("role") == "assistant" else None
        if tcs:
            need = {tc.get("id") for tc in tcs if tc.get("id")}
            j = i + 1
            got = set()
            while j < len(msgs) and msgs[j].get("role") == "tool":
                got.add(msgs[j].get("tool_call_id"))
                j += 1
            if need and not need.issubset(got):
                break
            out.extend(msgs[i:j])
            i = j
        elif m.get("role") == "tool":
            i += 1
        else:
            out.append(m)
            i += 1
    return out


def load_project_memory(interactive: bool = False) -> tuple[str, list[str]]:
    """Auto-load trusted ~/.bb/BB.md; ask before injecting local repo BB.md / CLAUDE.md."""
    con, esc = _ensure_ui()
    sources: list[str] = []
    chunks: list[str] = []
    candidates = [APP_DIR / "BB.md", Path.cwd() / "BB.md", Path.cwd() / "CLAUDE.md"]
    seen = set()
    for p in candidates:
        rp = os.path.normcase(os.path.abspath(str(p)))
        if rp in seen or not p.is_file() or path_is_denied(str(p)):
            continue
        seen.add(rp)
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore").strip()
            if not txt:
                continue
            is_global = p.parent == APP_DIR
            if not is_global:
                if not interactive:
                    continue
                con.print(f"[{TN_YELLOW}]found local instructions:[/] {esc(str(p))}")
                try:
                    ans = input("  load into system prompt? [y/N] ").lstrip("\ufeff").strip().lower()
                except (EOFError, KeyboardInterrupt):
                    ans = "n"
                if ans not in ("y", "yes"):
                    continue
            sources.append(p.name if p.parent == Path.cwd() else f"~/.bb/{p.name}")
            chunks.append(f"[{p.name}]\n{txt[:3500]}")
        except Exception:
            pass
    am_txt, am_src = _oh.load_auto_memory(APP_DIR, Path.cwd())
    if am_txt:
        sources.append(am_src)
        chunks.append(f"[AUTO MEMORY]\n{am_txt[:3500]}")
    return ("\n\n".join(chunks)[:8000], sources)


def save_session(session_id: str, provider: str, model_id: str, messages: list[dict], state: dict):
    import json

    try:
        SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
        payload = {
            "id": session_id,
            "updated": time.strftime("%Y-%m-%d %H:%M:%S"),
            "cwd": str(Path.cwd()),
            "provider": provider,
            "model": model_id,
            "in_tok": state["in_tok"],
            "out_tok": state["out_tok"],
            "tps": state["tps"],
            "messages": messages[1:],
        }
        data = json.dumps(payload, ensure_ascii=False)
        (SESSIONS_DIR / f"{session_id}.json").write_text(data, encoding="utf-8")
        LAST_SESSION.write_text(data, encoding="utf-8")
        files = sorted(
            [f for f in SESSIONS_DIR.glob("*.json") if f.name != "last.json"],
            key=lambda x: x.stat().st_mtime,
            reverse=True,
        )
        for old in files[20:]:
            try:
                old.unlink()
            except OSError:
                pass
    except Exception:
        pass


def load_session_file(path: Path) -> dict | None:
    import json

    try:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return None


def list_sessions() -> list[dict]:
    if not SESSIONS_DIR.is_dir():
        return []
    files = sorted(
        [f for f in SESSIONS_DIR.glob("*.json") if f.name != "last.json"],
        key=lambda x: x.stat().st_mtime,
        reverse=True,
    )
    out = []
    for f in files[:10]:
        d = load_session_file(f)
        if d:
            out.append(d)
    return out


def summarize_messages(client, model_id: str, older: list[dict]) -> str | None:
    lines = []
    for m in older:
        role = m.get("role", "?")
        if role == "tool":
            continue
        content = str(m.get("content", "")).strip()
        if content:
            lines.append(f"{role}: {content[:500]}")
    if not lines:
        return None
    try:
        resp = client.chat.completions.create(
            model=model_id,
            messages=[
                {
                    "role": "system",
                    "content": "Summarize this conversation tightly into bullet points preserving key file paths, commands run, decisions, and unresolved bugs.",
                },
                {"role": "user", "content": "\n".join(lines)[:9000]},
            ],
            stream=False,
        )
        return (resp.choices[0].message.content or "").strip() or None
    except Exception:
        return None


def tool_header(label: str, arg: str, color: str = TN_GREEN):
    con, esc = _ensure_ui()
    with TERM_LOCK:
        con.print(f"[{color}]\u25cf[/] [bold {TN_TEXT}]{esc(label)}[/]([{TN_MUTED}]{esc(short(arg))}[/])")


def tool_sub(text: str, color: str = TN_MUTED):
    con, esc = _ensure_ui()
    with TERM_LOCK:
        con.print(f"  [{TN_MUTED}]\u23bf[/]  [{color}]{esc(text)}[/]")


def ask_allow(anim: BannerAnim | None = None, prompt_lbl: str = "allow?", default_yes: bool = True, state: dict | None = None) -> bool:
    if state is not None and default_yes:
        tc = state.get("turn_confirm")
        if tc == "allow_all":
            tool_sub("auto-allowed (y*)", TN_GREEN)
            return True
        if tc == "deny_all":
            tool_sub("auto-declined (n*)", TN_YELLOW)
            return False
    if anim:
        anim.pause()
    try:
        hint = "[Y/n | y* | n*]" if default_yes else "[y/N]"
        ans = input(f"  \u23bf  {prompt_lbl} {hint} ").lstrip("\ufeff").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    finally:
        if anim:
            anim.resume()
    if not default_yes:
        return ans in ("y", "yes")
    if ans == "y*":
        if state is not None:
            state["turn_confirm"] = "allow_all"
        return True
    if ans == "n*":
        if state is not None:
            state["turn_confirm"] = "deny_all"
        return False
    if ans in ("", "y", "yes"):
        return True
    return False

def note_scroll(state: dict, lines_added: int, anim: BannerAnim | None):
    if not anim or not anim.active:
        return
    import shutil

    sz = shutil.get_terminal_size((100, 24))
    state["lake_lines"] = state.get("lake_lines", 0) + max(1, lines_added)
    if state["lake_lines"] + 18 >= sz.lines:
        anim.stop()


def run_shell_direct(cmd: str, state: dict | None = None, anim: BannerAnim | None = None) -> str:
    import subprocess

    con, esc = _ensure_ui()
    blocked = check_cmd_guard(cmd)
    if blocked:
        tool_header("PowerShell", cmd, TN_RED)
        tool_sub(f"blocked by guard: {blocked}", TN_RED)
        return f"Blocked by safety guard: {blocked}"
    tool_header("PowerShell", cmd, TN_CYAN)
    try:
        proc = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", cmd],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        out = ((proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")).strip()
        if out:
            lines = out.splitlines()
            shown = min(40, len(lines))
            if state is not None:
                note_scroll(state, shown + 3, anim)
            with TERM_LOCK:
                for line in lines[:40]:
                    con.print(f"  [{TN_TEXT}]{esc(line)}[/]")
                if len(lines) > 40:
                    con.print(f"  [{TN_MUTED}]\u23bf  +{len(lines) - 40} more lines[/]")
            return out[:8000]
        if state is not None:
            note_scroll(state, 3, anim)
        tool_sub(f"exit {proc.returncode}")
        return f"(exit {proc.returncode}, no output)"
    except Exception as ex:
        tool_sub(str(ex), TN_RED)
        return f"Error: {ex}"


def exec_tool(
    name: str,
    args: dict,
    mode: str,
    admin: bool,
    verbose: bool = False,
    anim: BannerAnim | None = None,
    state: dict | None = None,
) -> str:
    import subprocess

    con, esc = _ensure_ui()
    ok_hook, hook_msg = _oh.run_hooks("PreToolUse", name, args, APP_DIR)
    if not ok_hook:
        tool_header(name, str(args)[:60], TN_RED)
        tool_sub(f"blocked by hook: {hook_msg}", TN_RED)
        return f"Blocked by PreToolUse hook: {hook_msg}"
    if mode == "plan" and name in ("run_powershell", "write_file", "edit_file"):
        tool_header(name, str(args)[:60], TN_YELLOW)
        tool_sub("blocked: plan mode (read-only)", TN_YELLOW)
        return "Blocked in plan mode (read-only). Switch mode (Shift+Tab) to apply edits or run commands."
    ask_cmd = admin or mode in ("manual", "edits")
    ask_edit = admin or mode == "manual"

    if name == "run_powershell":
        cmd = str(args.get("command", "")).strip()
        if not cmd:
            return "Error: empty command."
        blocked = check_cmd_guard(cmd)
        if blocked:
            tool_header("PowerShell", cmd, TN_RED)
            tool_sub(f"blocked by guard: {blocked}", TN_RED)
            return f"Blocked by safety guard: {blocked}. Run manually if intended."
        risky_eval = bool(RISKY_EVAL_PATTERNS.search(cmd))
        tool_header("PowerShell", cmd, TN_YELLOW if risky_eval else TN_BLUE)
        if (ask_cmd or risky_eval) and not ask_allow(anim, "encoded/eval - allow?" if risky_eval else "allow?", default_yes=(not admin and not risky_eval), state=state):
            tool_sub("declined", TN_YELLOW)
            return "User declined to run command."
        try:
            proc = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", cmd],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            out = (proc.stdout or "") + (("\n[stderr]\n" + proc.stderr) if proc.stderr else "")
            out = out.strip()
            line_cnt = len(out.splitlines()) if out else 0
            truncated = len(out) > 12000
            note = f"{line_cnt} line(s) \u00b7 exit {proc.returncode}" if line_cnt else f"exit {proc.returncode}"
            if truncated:
                note += " (truncated)"
            if state is not None:
                note_scroll(state, 3 + (min(25, line_cnt) if verbose else 0), anim)
            tool_sub(note)
            if verbose and out:
                with TERM_LOCK:
                    for ol in out.splitlines()[:25]:
                        con.print(f"     [{TN_MUTED}]{esc(ol[:140])}[/]")
                    if line_cnt > 25:
                        con.print(f"     [{TN_MUTED}]... (+{line_cnt - 25} lines)[/]")
            res = out[:12000] if out else f"(exit {proc.returncode}, no output)"
            if truncated:
                res += f"\n... [truncated: showing first 12000 of {len(out)} chars; refine command]"
            return res
        except subprocess.TimeoutExpired:
            tool_sub("timed out (30s)", TN_RED)
            return "Error: command timed out after 30s."
        except Exception as e:
            tool_sub(str(e), TN_RED)
            return f"Error: {e}"

    if name == "read_file":
        p_raw = str(args.get("path", ""))
        if path_is_denied(p_raw):
            tool_header("Read", p_raw, TN_RED)
            tool_sub("blocked: protected path", TN_RED)
            return "Blocked: protected path."
        p = Path(os.path.expanduser(p_raw))
        tool_header("Read", str(p), TN_GREEN)
        if not p.is_file():
            tool_sub("file not found", TN_RED)
            return f"Error: file not found: {p}"
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
            s = max(1, int(args.get("start_line") or 1))
            e = int(args.get("end_line") or len(lines))
            shown = lines[s - 1 : e]
            chunk = "\n".join(f"{i}: {line}" for i, line in enumerate(shown, start=s))
            truncated = len(chunk) > 15000
            if state is not None:
                note_scroll(state, 2, anim)
            tool_sub(f"read {len(shown)} line(s)" + (" (truncated)" if truncated else ""))
            res = chunk[:15000] or "(empty file)"
            if truncated:
                res += "\n... [truncated: pass start_line/end_line to read further]"
            return res
        except Exception as ex:
            tool_sub(str(ex), TN_RED)
            return f"Error: {ex}"

    if name == "write_file":
        p_raw = str(args.get("path", ""))
        if path_is_denied(p_raw):
            tool_header("Write", p_raw, TN_RED)
            tool_sub("blocked: protected path", TN_RED)
            return "Blocked: protected path."
        p = Path(os.path.expanduser(p_raw))
        content = str(args.get("content", ""))
        tool_header("Write", f"{p} ({len(content.splitlines())} lines)", TN_PURPLE)
        if ask_edit and not ask_allow(anim, default_yes=(not admin), state=state):
            tool_sub("declined", TN_YELLOW)
            return "User declined file write."
        try:
            SNAPSHOT.capture_before_edit(p)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            if state is not None:
                note_scroll(state, 2, anim)
            tool_sub(f"wrote {len(content)} chars", TN_GREEN)
            return f"Wrote {len(content)} chars to {p}"
        except Exception as ex:
            tool_sub(str(ex), TN_RED)
            return f"Error: {ex}"

    if name == "edit_file":
        import difflib

        p_raw = str(args.get("path", ""))
        if path_is_denied(p_raw):
            tool_header("Edit", p_raw, TN_RED)
            tool_sub("blocked: protected path", TN_RED)
            return "Blocked: protected path."
        p = Path(os.path.expanduser(p_raw))
        tool_header("Edit", str(p), TN_PURPLE)
        if not p.is_file():
            tool_sub("file not found", TN_RED)
            return f"Error: file not found: {p}"
        old_t = str(args.get("old_text", ""))
        new_t = str(args.get("new_text", ""))
        if old_t == new_t:
            tool_sub("no-op: old_text == new_text", TN_YELLOW)
            return "Error: old_text and new_text are identical."
        text = p.read_text(encoding="utf-8", errors="replace")
        count = text.count(old_t) if old_t else 0
        if count == 0:
            tool_sub("old_text not found", TN_RED)
            file_lines = text.splitlines()
            probe = old_t.splitlines()[0].strip() if old_t.strip() else ""
            hint = ""
            if probe and file_lines:
                matches = difflib.get_close_matches(probe, [ln.strip() for ln in file_lines], n=2, cutoff=0.5)
                if matches:
                    hint = " Closest lines: " + " | ".join(matches)
            return f"Error: old_text not found in file.{hint}"
        if count > 1:
            line_nums = []
            idx = 0
            while True:
                pos = text.find(old_t, idx)
                if pos < 0:
                    break
                line_nums.append(str(text.count("\n", 0, pos) + 1))
                idx = pos + max(1, len(old_t))
            tool_sub(f"ambiguous ({count} matches)", TN_YELLOW)
            return f"Error: old_text matches {count} locations (lines {', '.join(line_nums)}). Include more surrounding context."
        diff = list(
            difflib.unified_diff(
                old_t.splitlines(True), new_t.splitlines(True), fromfile="before", tofile="after"
            )
        )
        if state is not None:
            note_scroll(state, min(24, len(diff)) + 3, anim)
        with TERM_LOCK:
            for line in diff[:24]:
                ls = line.rstrip("\n")
                if ls.startswith("+") and not ls.startswith("+++"):
                    con.print(f"     [{TN_GREEN}]{esc(ls)}[/]")
                elif ls.startswith("-") and not ls.startswith("---"):
                    con.print(f"     [{TN_RED}]{esc(ls)}[/]")
                else:
                    con.print(f"     [{TN_MUTED}]{esc(ls)}[/]")
        if ask_edit and not ask_allow(anim, default_yes=(not admin), state=state):
            tool_sub("declined", TN_YELLOW)
            return "User declined edit."
        SNAPSHOT.capture_before_edit(p)
        p.write_text(text.replace(old_t, new_t, 1), encoding="utf-8")
        tool_sub("applied", TN_GREEN)
        return f"Edited {p}"

    if name == "search_files":
        d_raw = str(args.get("directory", "."))
        pat = str(args.get("pattern", "*"))
        root = Path(os.path.expanduser(d_raw))
        tool_header("Search", f"{root} -> {pat}", TN_CYAN)
        if not root.exists():
            tool_sub("directory not found", TN_RED)
            return f"Error: directory not found: {root}"
        hits = []
        scanned = 0
        capped = False
        try:
            for item in root.rglob(pat):
                scanned += 1
                if scanned > 25000:
                    capped = True
                    break
                if any(part in SKIP_DIRS for part in item.parts) or path_is_denied(str(item)):
                    continue
                hits.append(str(item))
                if len(hits) >= 100:
                    break
        except Exception as ex:
            tool_sub(str(ex), TN_RED)
            return f"Error: {ex}"
        if state is not None:
            note_scroll(state, 2, anim)
        tool_sub(f"{len(hits)} match(es)" + (" (scan capped at 25k entries)" if capped else ""))
        res = "\n".join(hits) if hits else "No matches."
        if capped:
            res += "\n... [scan stopped at 25000 entries; narrow directory]"
        return res

    if name == "grep_content":
        d_raw = str(args.get("directory", "."))
        pat_raw = str(args.get("pattern", ""))
        fglob = str(args.get("file_glob") or "*")
        root = Path(os.path.expanduser(d_raw))
        tool_header("Grep", f"{pat_raw} in {root} ({fglob})", TN_CYAN)
        if not root.exists():
            tool_sub("directory not found", TN_RED)
            return f"Error: directory not found: {root}"
        try:
            rx = re.compile(pat_raw, re.IGNORECASE)
        except re.error:
            rx = re.compile(re.escape(pat_raw), re.IGNORECASE)
        hits = []
        try:
            targets = [root] if root.is_file() else root.rglob(fglob)
            for fp in targets:
                if not fp.is_file() or any(part in SKIP_DIRS for part in fp.parts) or path_is_denied(str(fp)):
                    continue
                try:
                    if fp.stat().st_size > 512_000:
                        continue
                    with fp.open("rb") as bf:
                        if b"\x00" in bf.read(1024):
                            continue
                    for lno, line in enumerate(fp.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                        if rx.search(line):
                            rel = str(fp.relative_to(root)) if root.is_dir() else fp.name
                            hits.append(f"{rel}:{lno}: {line.strip()[:140]}")
                            if len(hits) >= 80:
                                break
                except Exception:
                    continue
                if len(hits) >= 80:
                    break
        except Exception as ex:
            tool_sub(str(ex), TN_RED)
            return f"Error: {ex}"
        if state is not None:
            note_scroll(state, 2, anim)
        tool_sub(f"{len(hits)} hit(s)" + (" (capped at 80)" if len(hits) >= 80 else ""))
        return "\n".join(hits) if hits else "No matches."

    if name == "web_fetch":
        u = str(args.get("url", ""))
        tool_header("Fetch", u, TN_CYAN)
        res = _oh.web_fetch(u)
        tool_sub(f"{len(res)} chars")
        return res

    if name == "remember_note":
        n = str(args.get("note", ""))
        tool_header("Memory", n, TN_GREEN)
        res = _oh.remember_note(APP_DIR, Path.cwd(), n)
        tool_sub("saved")
        return res

    if name == "repo_map":
        d = str(args.get("directory", "."))
        md = int(args.get("max_depth") or 3)
        tool_header("RepoMap", f"{d} (depth={md})", TN_CYAN)
        res = _oh.repo_map(d, md, path_is_denied)
        if state is not None:
            note_scroll(state, 2, anim)
        tool_sub(f"{len(res.splitlines())} entries")
        return res

    if name == "git_status_diff":
        d = str(args.get("directory", "."))
        tool_header("Git", d, TN_CYAN)
        res = _oh.git_status_diff(d)
        if state is not None:
            note_scroll(state, 2, anim)
        tool_sub(f"{len(res.splitlines())} lines")
        return res

    if name == "multi_edit":
        eds = args.get("edits") or []
        for _e in eds: SNAPSHOT.capture_before_edit(Path(os.path.expanduser(str(_e.get("path","")))))
        tool_header("MultiEdit", f"{len(eds)} hunk(s)", TN_PURPLE)
        res = _oh.multi_edit(
            eds, path_is_denied, ask_edit,
            lambda: ask_allow(anim, default_yes=(not admin), state=state),
            con, esc,
            {"green": TN_GREEN, "red": TN_RED, "purple": TN_PURPLE, "muted": TN_MUTED},
        )
        if state is not None:
            note_scroll(state, min(18, len(eds) * 4), anim)
        tool_sub(res[:60], TN_GREEN if res.startswith("Applied") else TN_YELLOW)
        return res

    return f"Unknown tool: {name}"


def load_skills() -> dict[str, str]:
    return _oh.load_all_commands(APP_DIR, Path.cwd(), BUILTIN_SKILLS)


def print_shortcuts():
    con, _ = _ensure_ui()
    rows = [
        ("Ctrl+C", "clear draft (Up recalls); 2nd press exits"),
        ("Ctrl+D", "exit (press twice within 800ms when empty)"),
        ("Ctrl+G / Ctrl+X Ctrl+E", "open draft in VS Code ($EDITOR)"),
        ("Ctrl+L", "redraw screen (keeps input & history)"),
        ("Ctrl+O", "toggle verbose tool output"),
        ("Ctrl+R", "reverse search history"),
        ("Ctrl+S", "stash / restore draft (with cursor)"),
        ("Ctrl+_", "undo last input edit"),
        ("Shift+Tab / Alt+M", "cycle manual / accept edits / auto"),
        ("Alt+P", "switch model without clearing prompt"),
        ("Esc Esc", "clear draft (Up recalls); empty = rewind"),
        ("\\ + Enter / Ctrl+J", "newline (also Alt+Enter)"),
        ("Tab", "autocomplete /cmd, /model, /mode, @file"),
        ("Ctrl+A / Ctrl+E", "start / end of line"),
        ("Ctrl+K / Ctrl+U", "delete to end / start of line"),
        ("Ctrl+W / Ctrl+Y", "delete word / yank paste"),
        ("Alt+B / F / D", "back word / forward word / delete word"),
        ("Up / Down / Ctrl+P/N", "history & multiline cursor"),
        ("!cmd", "run PowerShell & share output into chat"),
        ("? / /shortcuts", "show this table"),
        ("/exit / /quit", "exit bb"),
    ]
    for k, desc in rows:
        con.print(f"  [{TN_BLUE}]{k:<22}[/] [{TN_TEXT}]{desc}[/]")


def main():
    APP_DIR.mkdir(parents=True, exist_ok=True)
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    con, esc = _ensure_ui()
    keys = load_keys()
    admin = is_admin()
    skills = load_skills()

    primary_spec = "gemini" if keys.get("GEMINI_API_KEY") else DEFAULT_MODEL
    model_spec = primary_spec
    cont_last = False
    pick_resume = False
    rest: list[str] = []
    argv = sys.argv[1:]
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "-m" and i + 1 < len(argv):
            model_spec = argv[i + 1]
            primary_spec = model_spec
            i += 2
        elif a in ("-c", "--continue"):
            cont_last = True
            i += 1
        elif a == "--resume":
            pick_resume = True
            i += 1
        else:
            rest.append(a)
            i += 1
    one_shot = " ".join(rest).strip() if rest else None

    provider, base_url, api_key, model_id = resolve_provider(model_spec, keys)
    if "-m" not in sys.argv[1:]:
        api_key = pick_best_key(provider) or api_key
        if _is_cooled(("model", provider, model_id, "")) or _is_cooled(("model", provider, model_id, api_key)) or _is_cooled(("key", provider, api_key)):
            for _al in FALLBACK_MODELS:
                _np, _nu, _, _nid = resolve_provider(_al, keys)
                _nk = pick_best_key(_np)
                if (_np == "ollama" or _nk) and not (_is_cooled(("model", _np, _nid, "")) or _is_cooled(("model", _np, _nid, _nk)) or _is_cooled(("key", _np, _nk))):
                    provider, base_url, api_key, model_id = _np, _nu, _nk, _nid
                    break
    if provider != "ollama" and not api_key:
        con.print(f"[err]missing API key for {provider}.[/] Add it to [info]{KEY_FILE}[/]")
        return

    mem_txt, mem_sources = load_project_memory(interactive=(one_shot is None))
    _rmap = _oh.auto_repo_context(Path.cwd(), HOME, path_is_denied) if one_shot is None else ""
    sys_prompt = (
        BASE_SYSTEM_PROMPT
        + (f"\n\n# Project Memory\n{mem_txt}" if mem_txt else "")
        + (f"\n\n# Repo Map\n{_rmap}" if _rmap else "")
    )
    messages: list[dict] = [{"role": "system", "content": sys_prompt}]
    state = {
        "in_tok": 0,
        "out_tok": 0,
        "tps": 0,
        "mode": "manual",
        "verbose": False,
        "stash": "",
        "stash_pos": 0,
        "last_ctrl_c": 0.0,
        "last_ctrl_d": 0.0,
        "hint": "",
        "hint_until": 0.0,
        "session_id": time.strftime("%Y%m%d-%H%M%S"),
        "lake": "auto",
        "lake_lines": 0,
        "mood": "idle",
        "mood_until": 0.0,
        "manual_model": False,
        "tier_mode": "auto",
        "active_tier": 2,
        "turn_confirm": None,
    }

    if cont_last:
        d = load_session_file(LAST_SESSION)
        if d:
            messages.extend(d.get("messages", []))
            state["session_id"] = d.get("id", state["session_id"])
            state["in_tok"] = int(d.get("in_tok", 0))
            state["out_tok"] = int(d.get("out_tok", 0))
            state["tps"] = int(d.get("tps", 0))
    elif pick_resume:
        saved = list_sessions()
        if not saved:
            con.print(f"[{TN_MUTED}]no saved sessions yet.[/]")
        else:
            for idx, d in enumerate(saved, 1):
                first = next((str(m.get("content", ""))[:50] for m in d.get("messages", []) if m.get("role") == "user"), "")
                con.print(f"  [{TN_BLUE}]{idx}[/]  {d.get('updated', '')}  [{TN_MUTED}]{esc(first)}[/]")
            try:
                pick = int(input("  resume #: ").strip()) - 1
                if 0 <= pick < len(saved):
                    d = saved[pick]
                    messages.extend(d.get("messages", []))
                    state["session_id"] = d.get("id", state["session_id"])
                    state["in_tok"] = int(d.get("in_tok", 0))
                    state["out_tok"] = int(d.get("out_tok", 0))
            except Exception:
                pass

    client_cache: dict[tuple[str, str], object] = {}
    client_holder = {"base_url": base_url, "api_key": api_key}
    client_lock = threading.Lock()

    def get_client():
        with client_lock:
            ck = (client_holder["base_url"], client_holder["api_key"])
            cli = client_cache.get(ck)
            if cli is None:
                from openai import OpenAI

                cli = OpenAI(base_url=ck[0], api_key=ck[1], timeout=10.0, max_retries=0)
                client_cache[ck] = cli
            return cli

    def reset_client(new_url: str, new_key: str):
        with client_lock:
            client_holder["base_url"] = new_url
            client_holder["api_key"] = new_key
            ck = (new_url, new_key)
            if ck not in client_cache:
                from openai import OpenAI

                client_cache[ck] = OpenAI(base_url=ck[0], api_key=ck[1], timeout=10.0, max_retries=0)

    use_stream_opts = True
    anim = None

    def maybe_recover_primary():
        nonlocal provider, base_url, api_key, model_id, use_stream_opts
        if state.get("manual_model"):
            return
        pp, purl, _, pid = resolve_provider(primary_spec, load_keys())
        if pid == model_id:
            return
        pkey = pick_best_key(pp)
        if pp != "ollama" and not pkey:
            return
        if not (_is_cooled(("model", pp, pid, "")) or _is_cooled(("model", pp, pid, pkey)) or _is_cooled(("key", pp, pkey))):
            provider, base_url, api_key, model_id = pp, purl, pkey, pid
            reset_client(base_url, api_key)
            use_stream_opts = True

    def next_fallback(current_model: str, tried: set[str]):
        live_keys = load_keys()
        for pass_cooled in (False, True):
            for alias in FALLBACK_MODELS:
                if alias in tried:
                    continue
                np, nurl, _, nid = resolve_provider(alias, live_keys)
                if nid == current_model:
                    tried.add(alias)
                    continue
                nkey = pick_best_key(np)
                if np != "ollama" and not nkey:
                    continue
                if not pass_cooled:
                    if _is_cooled(("model", np, nid, "")) or _is_cooled(("model", np, nid, nkey)) or _is_cooled(("key", np, nkey)):
                        continue
                tried.add(alias)
                return (alias, np, nurl, nkey, nid)
        ol_model = _oh.discover_ollama_model()
        if ol_model:
            ol_spec = f"ollama:{ol_model}"
            if ol_spec not in tried and ol_model != current_model:
                tried.add(ol_spec)
                return (ol_spec, "ollama", "http://localhost:11434/v1", "ollama", ol_model)
        return None

    def run_turn(user_text: str) -> bool:
        import json

        nonlocal use_stream_opts, provider, base_url, api_key, model_id

        interactive = one_shot is None
        Live = Markdown = None
        if interactive:
            from rich.live import Live as _Live
            from rich.markdown import Markdown as _Markdown

            Live, Markdown = _Live, _Markdown

        if state.get("tier_mode") == "auto" and not state.get("manual_model"):
            t_num = _oh.classify_task_tier(user_text, is_plan_mode=(state.get("mode") == "plan"))
            state["active_tier"] = t_num
            _tier_keys = load_keys()
            for cand in MODEL_TIERS.get(t_num, []):
                _tp, _tu, _, _tmid = resolve_provider(cand, _tier_keys)
                _tk = pick_best_key(_tp, _tmid)
                if (_tp == "ollama" or _tk) and not (_is_cooled(("model", _tp, _tmid, "")) or _is_cooled(("model", _tp, _tmid, _tk)) or _is_cooled(("key", _tp, _tk))):
                    provider, base_url, api_key, model_id = _tp, _tu, _tk, _tmid
                    reset_client(base_url, api_key)
                    break
        else:
            maybe_recover_primary()
        _lim = get_context_limit(model_id)
        _compact_at = min(int(_lim * 0.85), int(os.environ.get("BB_COMPACT_TOKENS", "60000")))
        if state["in_tok"] > 0 and state["in_tok"] >= _compact_at and len(messages) > 9:
            _sum = summarize_messages(get_client(), model_id, messages[1:-6])
            if _sum:
                messages[:] = [messages[0], {"role": "system", "content": f"Auto-compacted summary:\n{_sum}"}] + messages[-6:]
                con.print(f"[{TN_YELLOW}]auto-compacted context ({len(messages) - 1} msgs kept)[/]")
        SNAPSHOT.begin_turn()
        state["turn_confirm"] = None
        messages.append({"role": "user", "content": user_text})
        _user_mood = detect_prompt_mood(user_text)
        _turn_had_err = False
        _turn_had_win = False
        set_mood(state, _user_mood if _user_mood == "pout" else "thinking", 60.0)
        _t_lbl = TIER_LABELS.get(state.get("active_tier", 2), "T2")
        set_term_status(f"bb ? [{_t_lbl}] ? thinking...", busy=True)
        tried_fallbacks: set[str] = set()
        tried_key_slots: set[tuple[str, str, int]] = set()
        debug_mode = os.environ.get("BB_DEBUG") == "1"

        for _ in range(16):
            retries = 0
            spinner = ClaudeSpinner().start() if interactive else None
            while True:
                messages[:] = sanitize_messages(messages)
                send_msgs = []
                for m in _oh.compact_stale_tool_msgs(messages):
                    nm = dict(m)
                    if nm.get("tool_calls"):
                        if not nm.get("content"):
                            nm.pop("content", None)
                        cleaned = []
                        for tc in nm["tool_calls"]:
                            ntc = dict(tc)
                            if provider != "gemini":
                                ntc.pop("extra_content", None)
                            cleaned.append(ntc)
                        nm["tool_calls"] = cleaned
                    if provider in ("gemini", "groq") and "reasoning_content" in nm:
                        nm.pop("reasoning_content", None)
                    if provider != "openrouter" and "reasoning_details" in nm:
                        nm.pop("reasoning_details", None)
                    send_msgs.append(nm)

                req = {
                    "model": model_id,
                    "messages": send_msgs,
                    "tools": ([_t for _t in TOOLS if _t["function"]["name"] in ("read_file", "search_files", "grep_content", "web_fetch", "spawn_subagent", "repo_map", "git_status_diff")] if state["mode"] == "plan" else TOOLS),
                    "stream": True,
                }
                if use_stream_opts and provider != "gemini":
                    req["stream_options"] = {"include_usage": True}

                t_start = time.perf_counter()
                t_first = None
                text_buf = ""
                reasoning_buf = ""
                reasoning_details = None
                tc_map: dict[int, dict] = {}
                in_tok = 0
                out_tok = 0
                live = None
                last_md_t = 0.0

                try:
                    stream = get_client().chat.completions.create(**req)
                    for chunk in stream:
                        if getattr(chunk, "usage", None):
                            in_tok = chunk.usage.prompt_tokens or in_tok
                            out_tok = chunk.usage.completion_tokens or out_tok
                        if not chunk.choices:
                            continue
                        delta = chunk.choices[0].delta
                        rc = getattr(delta, "reasoning_content", None)
                        if rc:
                            reasoning_buf += rc
                        d_me = getattr(delta, "model_extra", None) or {}
                        if isinstance(d_me, dict):
                            if d_me.get("reasoning_content"):
                                reasoning_buf += str(d_me["reasoning_content"])
                            if d_me.get("reasoning_details"):
                                reasoning_details = d_me["reasoning_details"]
                        if delta.content:
                            if t_first is None:
                                t_first = time.perf_counter()
                                if spinner:
                                    spinner.stop()
                                    spinner = None
                                if interactive:
                                    live = Live(
                                        Markdown("", code_theme="monokai"),
                                        console=con,
                                        refresh_per_second=10,
                                        vertical_overflow="visible",
                                    )
                                    if anim: anim.pause()
                                    live.start()
                            text_buf += delta.content
                            if interactive and live:
                                now_t = time.perf_counter()
                                interval = 0.08 if len(text_buf) < 1500 else (0.20 if len(text_buf) < 4000 else 0.35)
                                if now_t - last_md_t >= interval:
                                    with TERM_LOCK:
                                        live.update(Markdown(text_buf, code_theme="monokai"))
                                    last_md_t = now_t
                            else:
                                sys.stdout.write(delta.content)
                                sys.stdout.flush()
                        if delta.tool_calls:
                            for tc in delta.tool_calls:
                                idx = tc.index if tc.index is not None else 0
                                entry = tc_map.setdefault(
                                    idx,
                                    {"id": "", "type": "function", "function": {"name": "", "arguments": ""}},
                                )
                                if tc.id:
                                    entry["id"] = tc.id
                                if tc.function and tc.function.name:
                                    entry["function"]["name"] += tc.function.name
                                if tc.function and tc.function.arguments:
                                    entry["function"]["arguments"] += tc.function.arguments
                                ec = getattr(tc, "extra_content", None)
                                if not ec:
                                    me = getattr(tc, "model_extra", None) or {}
                                    if isinstance(me, dict):
                                        ec = me.get("extra_content")
                                if not ec and hasattr(tc, "model_dump"):
                                    try:
                                        ec = tc.model_dump(exclude_none=True).get("extra_content")
                                    except Exception:
                                        pass
                                if not ec and hasattr(chunk, "model_dump"):
                                    try:
                                        _cd = chunk.model_dump(exclude_none=True)
                                        for _dtc in (_cd.get("choices") or [{}])[0].get("delta", {}).get("tool_calls") or []:
                                            if (_dtc.get("index") or 0) == idx and _dtc.get("extra_content"):
                                                ec = _dtc["extra_content"]
                                    except Exception:
                                        pass
                                if ec:
                                    entry["extra_content"] = ec
                    if live:
                        with TERM_LOCK:
                            live.update(Markdown(text_buf, code_theme="monokai"))
                            live.stop()
                            if anim: anim.resume()
                    if spinner:
                        spinner.stop()
                        spinner = None
                    break
                except KeyboardInterrupt:
                    messages[:] = sanitize_messages(messages)
                    if live:
                        live.stop()
                        if anim: anim.resume()
                    if spinner:
                        spinner.stop()
                    con.print(f"[{TN_MUTED}]cancelled.[/]")
                    set_mood(state, "idle", 0.0)
                    set_term_status(f"bb ? [{_t_lbl}] ? ready", busy=False)
                    return False
                except Exception as ex:
                    if live:
                        live.stop()
                        if anim: anim.resume()
                    _eb = getattr(ex, "body", None)
                    if not _eb and getattr(ex, "response", None) is not None:
                        try:
                            _eb = ex.response.text
                        except Exception:
                            pass
                    msg = f"{ex} | {_eb}" if _eb and str(_eb) not in str(ex) else str(ex)
                    low = msg.lower()
                    if "stream_options" in low and use_stream_opts:
                        use_stream_opts = False
                        continue
                    if "thought_signature" in low and "invalid" in low and retries == 0:
                        for m in messages:
                            for tc in m.get("tool_calls") or []:
                                tc.pop("extra_content", None)
                        retries += 1
                        continue

                    if "free-models-per-day" in low:
                        _cool(("key", provider, api_key), 1800)
                    elif "401" in low or "invalid api key" in low or "missing authentication" in low:
                        _cool(("key", provider, api_key), 3600)
                    elif "404" in low or "unavailable" in low:
                        _cool(("model", provider, model_id, ""), 3600)
                    elif "503" in low or "overloaded" in low or "high demand" in low:
                        _cool(("model", provider, model_id, ""), 60)
                    elif any(w in low for w in ("timeout", "timed out", "connection")):
                        _cool(("model", provider, model_id, ""), 180)
                    elif "429" in low or "quota" in low or "resource_exhausted" in low or "rate limit" in low:
                        if provider == "gemini":
                            _cool(("model", provider, model_id, api_key), 65)
                        else:
                            _cool(("key", provider, api_key), 300)

                    quota_or_auth = any(
                        tok in low
                        for tok in ("429", "401", "quota", "resource_exhausted", "rate limit", "free-models-per-day", "missing authentication")
                    )
                    if quota_or_auth and not text_buf:
                        rot = rotate_key(provider, tried_key_slots, model_id=model_id)
                        if rot:
                            api_key, slot_i, slot_n = rot
                            reset_client(base_url, api_key)
                            retries = 0
                            if debug_mode:
                                con.print(f"[{TN_MUTED}][debug] key -> {provider} #{slot_i + 1}/{slot_n}[/]")
                            continue

                    transient = any(
                        code in low
                        for code in (
                            "429", "500", "502", "503", "504", "overloaded", "high demand",
                            "timeout", "timed out", "connection", "quota", "resource_exhausted",
                            "rate limit", "free-models-per-day",
                        )
                    )
                    unavailable = any(u in low for u in ("404", "unavailable", "401", "missing authentication", "invalid api key"))
                    if (transient or unavailable) and not text_buf:
                        fb = next_fallback(model_id, tried_fallbacks)
                        if fb:
                            alias, provider, base_url, api_key, model_id = fb
                            reset_client(base_url, api_key)
                            use_stream_opts = True
                            retries = 0
                            if debug_mode:
                                con.print(f"[{TN_MUTED}][debug] fallback -> {provider}/{model_id}[/]")
                            continue
                        if transient and retries < 1:
                            retries += 1
                            time.sleep(0.25)
                            continue

                    if spinner:
                        spinner.stop()
                    messages[:] = sanitize_messages(messages)
                    set_mood(state, "pout", 8.0)
                    set_term_status(f"bb ? [{_t_lbl}] ? ready", busy=False)
                    con.print(f"[err]error ({provider}/{model_id}):[/] {esc(msg[:350])}")
                    return False

            if not interactive and text_buf and not text_buf.endswith("\n"):
                sys.stdout.write("\n")
                sys.stdout.flush()

            t_end = time.perf_counter()
            gen_sec = max(0.05, t_end - (t_first or t_start))
            est_out = out_tok if out_tok > 0 else max(0, len(text_buf) // 4)
            if in_tok > 0:
                state["in_tok"] = in_tok
            if est_out > 0:
                state["out_tok"] = est_out
                state["tps"] = int(round(est_out / gen_sec))

            assistant_msg: dict = {"role": "assistant"}
            if text_buf:
                assistant_msg["content"] = text_buf
            elif not tc_map:
                assistant_msg["content"] = ""
            if reasoning_buf:
                assistant_msg["reasoning_content"] = reasoning_buf
            if reasoning_details:
                assistant_msg["reasoning_details"] = reasoning_details

            if tc_map:
                ordered = []
                for k in sorted(tc_map):
                    entry = tc_map[k]
                    fn_name = entry["function"]["name"].strip() or "run_powershell"
                    entry["function"]["name"] = fn_name
                    if not entry["id"]:
                        entry["id"] = f"{fn_name}_{k}_{int(time.time() * 1000) % 100000}"
                    ordered.append(entry)
                assistant_msg["tool_calls"] = ordered
                messages.append(assistant_msg)
                for tc in ordered:
                    fn_name = tc["function"]["name"]
                    raw_args = tc["function"]["arguments"] or "{}"
                    try:
                        parsed = json.loads(raw_args)
                        if not isinstance(parsed, dict):
                            raise ValueError("tool arguments must be a JSON object")
                    except Exception as jerr:
                        result = f"Error: invalid JSON arguments for {fn_name} ({jerr}). Retry with valid JSON."
                        _turn_had_err = True
                    else:
                        if fn_name == "spawn_subagent":
                            _st = str(parsed.get("task", ""))
                            _sm = str(parsed.get("mode", "explore"))
                            tool_header("Subagent", f"{_sm}: {_st}", TN_PURPLE)
                            result = _oh.spawn_subagent(
                                _st, _sm, get_client(), model_id, provider, exec_tool, TOOLS, SUBAGENT_LOG, admin
                            )
                            tool_sub(f"done ({len(result)} chars)")
                        else:
                            result = exec_tool(
                                fn_name, parsed, state["mode"], admin, state["verbose"], anim=anim, state=state
                            )
                        _oh.run_hooks("PostToolUse", fn_name, parsed, APP_DIR, {"result_len": len(result)})
                        _rl = result.lower()
                        if any(w in _rl for w in ("blocked", "declined", "error:", "timed out")):
                            _turn_had_err = True
                            set_mood(state, "pout", 10.0)
                        elif any(w in _rl for w in ("all_pass", "pass", "applied", "wrote ", "exit 0")):
                            _turn_had_win = True
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc["id"],
                            "name": fn_name,
                            "content": result,
                        }
                    )
                continue

            messages.append(assistant_msg)
            if interactive and anim:
                import shutil as _sh

                _sz = _sh.get_terminal_size((100, 24))
                _est = sum(max(1, len(ln) // max(40, _sz.columns) + 1) for ln in (text_buf or "").splitlines()) + 3
                note_scroll(state, _est, anim)
            save_session(state["session_id"], provider, model_id, messages, state)
            break

        if _user_mood == "blush" and not _turn_had_err:
            set_mood(state, "blush", 9.0)
        elif _user_mood == "pout" or _turn_had_err:
            set_mood(state, "pout", 8.0)
        elif _turn_had_win:
            set_mood(state, "happy", 7.0)
        else:
            set_mood(state, "idle", 0.0)
        set_term_status(f"bb ? [{_t_lbl}] ? ready", busy=False)
        if interactive:
            print()
        return True

    if one_shot:
        ok = run_turn(one_shot)
        raise SystemExit(0 if ok is not False else 1)

    import tempfile
    from prompt_toolkit import PromptSession
    from prompt_toolkit.completion import Completer, Completion
    from prompt_toolkit.document import Document
    from prompt_toolkit.formatted_text import FormattedText
    from prompt_toolkit.history import FileHistory
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.styles import Style

    class CodeCompleter(Completer):
        def __init__(self, sk: dict[str, str]):
            self.cmds = sorted(
                {
                    "help", "model", "mode", "tier", "plan", "init", "memory", "explain", "test", "fix", "diff", "review", "commit", "tasks", "hooks", "context", "doctor", "bug", "status", "quota", "keys", "key", "clear",
                    "compact", "resume", "rewind", "undo", "banner", "lake",
                    "face", "shortcuts", "exit", "quit",
                }
                | set(sk.keys())
            )

        def get_completions(self, document, complete_event):
            txt = document.text_before_cursor
            if txt.startswith("/model "):
                frag = txt[7:].lower()
                for a in sorted(ALIASES.keys()):
                    if a.startswith(frag):
                        yield Completion(a, start_position=-len(frag))
                return
            if txt.startswith("/mode "):
                frag = txt[6:].lower()
                for m in ("manual", "edits", "plan", "auto"):
                    if m.startswith(frag):
                        yield Completion(m, start_position=-len(frag))
                return
            if txt.startswith("/lake "):
                frag = txt[6:].lower()
                for m in ("auto", "off", "skate", "fish", "hockey", "kite"):
                    if m.startswith(frag):
                        yield Completion(m, start_position=-len(frag))
                return
            if txt.startswith("/face "):
                frag = txt[6:].lower()
                for m in ("idle", "thinking", "pout", "happy", "blush"):
                    if m.startswith(frag):
                        yield Completion(m, start_position=-len(frag))
                return
            if txt.startswith("/") and " " not in txt:
                frag = txt[1:].lower()
                for c in self.cmds:
                    if c.startswith(frag):
                        yield Completion(c, start_position=-len(frag))
                return
            m = re.search(r"@([^\s]*)$", txt)
            if m:
                frag = m.group(1)
                expanded = os.path.expanduser(frag or ".")
                p = Path(expanded)
                if frag.endswith(("/", "\\")) or p.is_dir():
                    parent, prefix = p, ""
                else:
                    parent, prefix = (p.parent if p.parent else Path(".")), p.name.lower()
                if parent.is_dir():
                    count = 0
                    try:
                        for item in sorted(parent.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                            if item.name.startswith(".") and not prefix.startswith("."):
                                continue
                            if prefix and not item.name.lower().startswith(prefix):
                                continue
                            if path_is_denied(str(item)):
                                continue
                            disp = item.name + ("/" if item.is_dir() else "")
                            rep = str(item) + ("/" if item.is_dir() else "")
                            yield Completion(rep, start_position=-len(frag), display=disp)
                            count += 1
                            if count >= 20:
                                break
                    except Exception:
                        pass

    def flash_hint(msg: str, secs: float = 2.0):
        state["hint"] = msg
        state["hint_until"] = time.monotonic() + secs

    def cycle_mode(app):
        if admin:
            flash_hint("admin mode stays manual")
            app.invalidate()
            return
        idx = MODE_ORDER.index(state["mode"])
        state["mode"] = MODE_ORDER[(idx + 1) % len(MODE_ORDER)]
        state["hint"] = ""
        app.invalidate()

    def open_external_editor(buf):
        import shlex
        import shutil
        import subprocess

        fd, tmp_path = tempfile.mkstemp(suffix=".md", prefix="bb-draft-")
        os.close(fd)
        try:
            Path(tmp_path).write_text(buf.text, encoding="utf-8")
            env_ed = os.environ.get("EDITOR")
            if env_ed:
                ed_cmd = shlex.split(env_ed) + [tmp_path]
            else:
                vs = shutil.which("code.cmd") or shutil.which("code")
                ed_cmd = [vs, "--wait", tmp_path] if vs else ["notepad.exe", tmp_path]
            subprocess.run(ed_cmd)
            edited = Path(tmp_path).read_text(encoding="utf-8").rstrip("\r\n")
            buf.set_document(Document(edited, len(edited)), bypass_readonly=True)
        except Exception as ex:
            flash_hint(f"editor error: {str(ex)[:40]}", 3.0)
        finally:
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    def rewind_last_turn():
        if len(messages) <= 1:
            flash_hint("nothing to rewind")
            return
        while len(messages) > 1 and messages[-1].get("role") != "user":
            messages.pop()
        if len(messages) > 1 and messages[-1].get("role") == "user":
            messages.pop()
        reverted = SNAPSHOT.rollback()
        save_session(state["session_id"], provider, model_id, messages, state)
        tag = f" + reverted {len(reverted)} file(s)" if reverted else ""
        flash_hint(f"rewound last turn ({len(messages) - 1} msgs left){tag}")

    kb = KeyBindings()

    @kb.add("enter")
    def _enter_or_backslash(event):
        buf = event.current_buffer
        if buf.complete_state and buf.complete_state.current_completion:
            buf.apply_completion(buf.complete_state.current_completion)
            return
        if buf.document.text_before_cursor.endswith("\\"):
            buf.delete_before_cursor(1)
            buf.insert_text("\n")
            return
        buf.validate_and_handle()

    @kb.add("s-tab")
    @kb.add("escape", "m")
    def _cycle_mode(event):
        cycle_mode(event.app)

    @kb.add("escape", "p")
    def _switch_model_quick(event):
        nonlocal provider, base_url, api_key, model_id, use_stream_opts
        live_keys = load_keys()
        avail = []
        for a in ALIASES:
            np, nurl, nkey, nid = resolve_provider(a, live_keys)
            if np == "ollama" or nkey:
                avail.append((a, np, nurl, nkey, nid))
        if not avail:
            flash_hint("no models configured")
            event.app.invalidate()
            return
        cur_i = next((i for i, x in enumerate(avail) if x[4] == model_id), -1)
        a, provider, base_url, api_key, model_id = avail[(cur_i + 1) % len(avail)]
        state["manual_model"] = True
        reset_client(base_url, api_key)
        use_stream_opts = True
        flash_hint(f"model -> {a} ({provider}/{model_id})", 2.5)
        event.app.invalidate()

    @kb.add("c-j")
    @kb.add("escape", "enter")
    def _newline(event):
        event.current_buffer.insert_text("\n")

    @kb.add("c-l")
    def _clear_screen(event):
        event.app.renderer.clear()
        draw_banner_scene(anim, BANNER_FILE, state)

    @kb.add("c-c")
    def _ctrl_c(event):
        buf = event.current_buffer
        now = time.monotonic()
        if buf.text:
            session.history.append_string(buf.text)
            buf.reset()
            state["last_ctrl_c"] = now
            flash_hint("cleared draft (Up to recall) - Ctrl+C again to exit", 2.0)
            event.app.invalidate()
            return
        if now - state["last_ctrl_c"] <= 2.0:
            event.app.exit(exception=EOFError())
        else:
            state["last_ctrl_c"] = now
            flash_hint("press Ctrl+C again to exit", 2.0)
            event.app.invalidate()

    @kb.add("c-d")
    def _ctrl_d(event):
        buf = event.current_buffer
        if buf.text:
            buf.delete(count=1)
            return
        now = time.monotonic()
        if now - state["last_ctrl_d"] <= 0.8:
            event.app.exit(exception=EOFError())
        else:
            state["last_ctrl_d"] = now
            flash_hint("press Ctrl+D again to exit", 0.85)
            event.app.invalidate()

    @kb.add("c-_")
    def _undo(event):
        event.current_buffer.undo()

    @kb.add("c-o")
    def _toggle_verbose(event):
        state["verbose"] = not state["verbose"]
        flash_hint(f"verbose tool output: {'on' if state['verbose'] else 'off'}")
        event.app.invalidate()

    @kb.add("c-s")
    def _stash(event):
        buf = event.current_buffer
        if buf.text:
            state["stash"] = buf.text
            state["stash_pos"] = buf.cursor_position
            buf.reset()
            flash_hint("stashed draft (Ctrl+S to restore)")
        elif state["stash"]:
            txt = state["stash"]
            pos = min(len(txt), int(state.get("stash_pos", len(txt))))
            state["stash"] = ""
            state["stash_pos"] = 0
            buf.set_document(Document(txt, pos), bypass_readonly=True)
            flash_hint("restored draft")
        event.app.invalidate()

    @kb.add("c-g")
    @kb.add("c-x", "c-e")
    def _external_editor(event):
        if anim:
            anim.pause()
        try:
            open_external_editor(event.current_buffer)
        finally:
            if anim:
                anim.resume()
        event.app.invalidate()

    @kb.add("escape", "escape")
    def _double_esc(event):
        buf = event.current_buffer
        if buf.text:
            session.history.append_string(buf.text)
            buf.reset()
            flash_hint("cleared draft (Up to recall)")
        else:
            rewind_last_turn()
        event.app.invalidate()

    tw_cache = {"t": 0.0, "w": 99}

    def term_width() -> int:
        import shutil

        now_t = time.perf_counter()
        if now_t - tw_cache["t"] > 0.25:
            tw_cache["w"] = max(40, shutil.get_terminal_size((100, 24)).columns - 1)
            tw_cache["t"] = now_t
        return tw_cache["w"]

    def bottom_toolbar():
        w = term_width()
        rule = "\u2500" * w
        v_tag = " \u00b7 verbose" if state["verbose"] else ""
        if state.get("hint") and time.monotonic() < state.get("hint_until", 0.0):
            left_txt = state["hint"]
            left_color = TN_YELLOW
        elif admin:
            left_txt = f"admin \u00b7 manual mode on{v_tag}" if w >= 55 else "admin"
            left_color = TN_RED
        else:
            tier_tag = f"[{TIER_LABELS.get(state.get('active_tier',2), 'T2')}] "
            label, left_color = MODE_META[state["mode"]]
            label = tier_tag + label
            left_txt = f"{label}{v_tag} (shift+tab to cycle)" if w >= 74 else f"{label}{v_tag}"

        in_txt = fmt_tok(state["in_tok"])
        out_txt = fmt_tok(state["out_tok"])
        tps_txt = f"{state['tps']} t/s" if state["tps"] > 0 else "- t/s"
        ctx_limit = get_context_limit(model_id)
        ctx_pct = min(100, int(round((state["in_tok"] / ctx_limit) * 100))) if state["in_tok"] > 0 else 0
        pct_txt = f" ({ctx_pct}%)"
        pct_color = TN_RED if ctx_pct >= 85 else (TN_YELLOW if ctx_pct >= 60 else TN_MUTED)

        right_plain = f"\u2191 {in_txt}{pct_txt}  \u2193 {out_txt}  \u00b7  {tps_txt}"
        pad = max(1, w - len(left_txt) - len(right_plain))

        return FormattedText(
            [
                (TN_MUTED, rule),
                ("", "\n"),
                (left_color, left_txt),
                ("", " " * pad),
                (TN_BLUE, f"\u2191 {in_txt}"),
                (pct_color, pct_txt),
                ("", "  "),
                (TN_GREEN, f"\u2193 {out_txt}"),
                (TN_MUTED, "  \u00b7  "),
                (TN_YELLOW, tps_txt),
            ]
        )

    pt_style = Style.from_dict(
        {
            "bottom-toolbar": "bg:default noreverse",
            "bottom-toolbar.text": "bg:default noreverse",
            "prompt": f"{TN_BLUE} bold",
            "rule": TN_MUTED,
        }
    )

    session = PromptSession(
        history=FileHistory(str(HISTORY_FILE)),
        bottom_toolbar=bottom_toolbar,
        key_bindings=kb,
        completer=CodeCompleter(skills),
        complete_while_typing=False,
        enable_history_search=True,
        refresh_interval=0.5,
        style=pt_style,
    )
    session.app.ttimeoutlen = 0.3

    anim = BannerAnim(state, BANNER_FILE)
    draw_banner_scene(anim, BANNER_FILE, state)
    if mem_sources:
        con.print(f"[{TN_MUTED}]memory: {', '.join(mem_sources)}[/]")
        note_scroll(state, 1, anim)
    if cont_last or pick_resume:
        con.print(f"[{TN_MUTED}]resumed session {state['session_id']} ({len(messages) - 1} msgs)[/]")
        note_scroll(state, 1, anim)

    threading.Thread(target=get_client, daemon=True).start()

    try:
        while True:
            try:
                top_rule = "\u2500" * term_width()
                user_in = session.prompt(
                    FormattedText([("class:rule", top_rule + "\n"), ("class:prompt", "\u276f ")])
                )
            except KeyboardInterrupt:
                continue
            except EOFError:
                break

            _enable_win_vt()
            text = user_in.strip()
            if not text:
                continue

            if text.lower() in ("/exit", "/quit", "exit", "quit"):
                break

            if text == "?":
                note_scroll(state, 22, anim)
                print_shortcuts()
                continue

            if text.startswith("!"):
                _cmd = text[1:].strip()
                _out = run_shell_direct(_cmd, state=state, anim=anim)
                if _out:
                    messages.append({"role": "user", "content": f"Ran PowerShell command `{_cmd}`:\n```\n{_out}\n```"})
                    messages.append({"role": "assistant", "content": "Noted."})
                print()
                continue

            if text.startswith("/"):
                parts = text.split(maxsplit=1)
                cmd = parts[0].lower().lstrip("/")
                arg = parts[1].strip() if len(parts) > 1 else ""

                if cmd == "explain":
                    target_e = arg or "this codebase architecture and main entrypoints"
                    run_turn(f"Explain clearly and concisely (architecture, data flow, key functions, gotchas): {target_e}")
                    continue

                if cmd == "test":
                    run_turn("Detect the project test runner (pytest, unittest, npm test, cargo test, or go test), run it via run_powershell, and summarize pass/fail concisely.")
                    continue

                if cmd == "fix":
                    hint_f = f" Focus on: {arg}" if arg else ""
                    run_turn(f"Run tests or check recent errors in this workspace, identify the root cause, fix it cleanly with edit_file/multi_edit, and re-run verification.{hint_f}")
                    continue

                if cmd == "tier":
                    sub = arg.lower()
                    if sub in ("1", "2", "3"):
                        state["tier_mode"] = "manual"
                        state["active_tier"] = int(sub)
                        cand = MODEL_TIERS[int(sub)][0]
                        provider, base_url, api_key, model_id = resolve_provider(cand, load_keys())
                        reset_client(base_url, api_key)
                        con.print(f"[{TN_CYAN}]tier locked to {TIER_LABELS[int(sub)]} ({model_id})[/]")
                    elif sub in ("auto", "off"):
                        state["tier_mode"] = "auto"
                        state["manual_model"] = False
                        con.print(f"[{TN_GREEN}]auto-tier routing enabled[/]")
                    else:
                        con.print(f"[{TN_MUTED}]tier: {TIER_LABELS.get(state.get('active_tier',2))} (mode: {state.get('tier_mode','auto')}) — use: /tier 1 | 2 | 3 | auto[/]")
                    continue

                if cmd == "plan":
                    if admin:
                        con.print(f"[{TN_RED}]admin mode stays manual.[/]")
                        continue
                    state["mode"] = "plan"
                    if arg:
                        run_turn(arg)
                    else:
                        con.print(f"[{TN_CYAN}]plan mode on (read-only; Shift+Tab to switch back)[/]")
                    continue

                if cmd == "init":
                    if anim: anim.pause()
                    try:
                        con.print(f"[{TN_GREEN}]{_oh.cmd_init(Path.cwd())}[/]")
                    finally:
                        if anim: anim.resume()
                    note_scroll(state, 2, anim)
                    continue

                if cmd == "memory":
                    mf = _oh.memory_file_for(APP_DIR, Path.cwd())
                    con.print(f"[{TN_BLUE}]active:[/] {', '.join(mem_sources) if mem_sources else 'none'}")
                    con.print(f"[{TN_MUTED}]auto-memory:[/] {mf}")
                    if arg:
                        con.print(f"[{TN_GREEN}]{_oh.remember_note(APP_DIR, Path.cwd(), arg)}[/]")
                    note_scroll(state, 3, anim)
                    continue

                if cmd == "diff":
                    lines_n = _oh.cmd_diff(Path.cwd(), con, {"green": TN_GREEN, "red": TN_RED, "cyan": TN_CYAN, "muted": TN_MUTED})
                    note_scroll(state, lines_n, anim)
                    continue

                if cmd == "review":
                    run_turn("Run `git status -sb` and `git diff` via run_powershell, then review all changes concisely for bugs, security risks, and missing tests.")
                    continue

                if cmd == "commit":
                    run_turn("Run `git status -sb` and `git diff` via run_powershell, stage & commit with a concise conventional commit message (ask before running git commit).")
                    continue

                if cmd == "tasks":
                    if not SUBAGENT_LOG:
                        con.print(f"[{TN_MUTED}]no subagents run yet.[/]")
                    else:
                        for idx_s, s_item in enumerate(SUBAGENT_LOG[-10:], 1):
                            con.print(f"  [{TN_PURPLE}]{idx_s}[/] [{s_item['mode']}] {s_item['task']}  [{TN_MUTED}]{s_item['sec']}s · {s_item['status']}[/]")
                    note_scroll(state, len(SUBAGENT_LOG) + 2, anim)
                    continue

                if cmd == "hooks":
                    hks = _oh.load_hooks(APP_DIR)
                    if not hks:
                        con.print(f"[{TN_MUTED}]no hooks yet. add PreToolUse/PostToolUse rules to {APP_DIR / 'hooks.json'}[/]")
                    else:
                        for ev, items in hks.items():
                            con.print(f"  [{TN_BLUE}]{ev}[/] ({len(items)} rule(s))")
                    note_scroll(state, 3, anim)
                    continue

                if cmd == "context":
                    _oh.cmd_context(messages, state["in_tok"], get_context_limit(model_id), con, {"blue": TN_BLUE, "cyan": TN_CYAN, "green": TN_GREEN, "yellow": TN_YELLOW, "red": TN_RED, "muted": TN_MUTED})
                    note_scroll(state, 3, anim)
                    continue

                if cmd == "doctor":
                    _oh.cmd_doctor(APP_DIR, load_key_pools(), COOLDOWN_UNTIL, con, {"blue": TN_BLUE, "green": TN_GREEN, "red": TN_RED})
                    note_scroll(state, 9, anim)
                    continue

                if cmd == "bug":
                    diag = HOME / "Documents" / "bb-diagnostic.txt"
                    diag.parent.mkdir(parents=True, exist_ok=True)
                    diag.write_text(
                        f"bb {__version__}\nmodel={provider}/{model_id}\nmode={state['mode']}\nkeys={ {k: len(v) for k, v in load_key_pools().items()} }\ncwd={Path.cwd()}\n",
                        encoding="utf-8",
                    )
                    con.print(f"[{TN_GREEN}]saved sanitized diagnostic -> {diag}[/]")
                    note_scroll(state, 2, anim)
                    continue

                if cmd == "help":
                    note_scroll(state, 16, anim)
                    con.print(
                        f"[{TN_BLUE}]/model <name>[/]   switch model ({', '.join(ALIASES.keys())}, ollama:...)\n"
                        f"[{TN_BLUE}]/mode [m][/]       manual | edits | plan | auto (Shift+Tab / Alt+M)\n"
                        f"[{TN_BLUE}]/plan [task][/]    read-only planning mode\n"
                        f"[{TN_BLUE}]/init / /memory[/]   generate BB.md / view & add MEMORY.md\n"
                        f"[{TN_BLUE}]/diff / /review / /commit[/]  git diff, code review, commit\n"
                        f"[{TN_BLUE}]/explain / /test / /fix[/]   codebase walkthrough, run tests, auto-fix\n"
                        f"[{TN_BLUE}]/tasks / /hooks / /context / /doctor / /bug[/]  tools & health\n"
                        f"[{TN_BLUE}]/face [mood][/]    idle | thinking | pout | happy | blush\n"
                        f"[{TN_BLUE}]/lake [mode][/]    auto | off | skate | fish | hockey | kite\n"
                        f"[{TN_BLUE}]/status[/]         model, mode, mood, memory, session, tokens\n"
                        f"[{TN_BLUE}]/resume[/]         list & resume saved session\n"
                        f"[{TN_BLUE}]/rewind / /undo[/] undo last turn\n"
                        f"[{TN_BLUE}]/compact[/]        AI-summarize older turns\n"
                        f"[{TN_BLUE}]/clear[/]          reset chat + token counters\n"
                        f"[{TN_BLUE}]/quota[/]          show tier, key cooldowns, Ollama & undo stack\n"
                        f"[{TN_BLUE}]/keys / /key[/]    show pools / rotate active key\n"
                        f"[{TN_BLUE}]/shortcuts[/]      official Claude Code shortcut table (?)\n"
                        f"[{TN_BLUE}]/banner[/]         re-pin live portrait + frozen lake\n"
                        f"[{TN_BLUE}]!<cmd>[/]          run PowerShell & share output into chat\n"
                        f"[{TN_BLUE}]skills[/]          " + "  ".join(f"/{k}" for k in sorted(skills)) + "\n"
                        f"[{TN_BLUE}]/exit / /quit[/]   quit"
                    )
                    continue

                if cmd in ("rewind", "undo"):
                    rewind_last_turn()
                    note_scroll(state, 2, anim)
                    con.print(f"[{TN_MUTED}]{state['hint']}[/]")
                    continue

                if cmd == "shortcuts":
                    note_scroll(state, 22, anim)
                    print_shortcuts()
                    continue

                if cmd == "face":
                    parts_f = arg.lower().split()
                    sub = parts_f[0] if parts_f else ""
                    dur = 5.0
                    if len(parts_f) > 1:
                        try:
                            dur = max(1.0, float(parts_f[1]))
                        except ValueError:
                            pass
                    if sub in ("idle", "thinking", "pout", "happy", "blush"):
                        set_mood(state, sub, 0.0 if sub == "idle" else dur)
                        if not anim.active:
                            draw_banner_scene(anim, BANNER_FILE, state)
                        con.print(f"[{TN_CYAN}]face -> {sub}[/]")
                        note_scroll(state, 2, anim)
                    else:
                        note_scroll(state, 2, anim)
                        con.print(f"[{TN_MUTED}]face: {current_mood(state)}  (use: /face idle|thinking|pout|happy|blush)[/]")
                    continue

                if cmd == "lake":
                    sub = arg.lower()
                    if not sub:
                        state["lake"] = "off" if state["lake"] != "off" else "auto"
                    elif sub in ("on", "auto"):
                        state["lake"] = "auto"
                    elif sub in ("off", "skate", "fish", "hockey", "kite"):
                        state["lake"] = sub
                    else:
                        con.print(f"[{TN_MUTED}]use: /lake [auto | off | skate | fish | hockey | kite][/]")
                        continue
                    if state["lake"] == "off":
                        with TERM_LOCK:
                            sys.stdout.write("\x1b7")
                            for _r in range(1, 15):
                                sys.stdout.write(f"\x1b[{_r};35H\x1b[K")
                            sys.stdout.write("\x1b8")
                            sys.stdout.flush()
                    else:
                        draw_banner_scene(anim, BANNER_FILE, state)
                    con.print(f"[{TN_CYAN}]lake: {state['lake']}[/]")
                    note_scroll(state, 2, anim)
                    continue

                if cmd == "banner":
                    draw_banner_scene(anim, BANNER_FILE, state)
                    continue

                if cmd == "status":
                    limit = get_context_limit(model_id)
                    pct = min(100, int(round((state["in_tok"] / limit) * 100))) if state["in_tok"] > 0 else 0
                    note_scroll(state, 9, anim)
                    con.print(
                        f"[{TN_BLUE}]model[/]    {esc(provider)} \u00b7 {esc(model_id)}\n"
                        f"[{TN_BLUE}]mode[/]     {'admin (manual)' if admin else state['mode']}\n"
                        f"[{TN_BLUE}]face[/]     {current_mood(state)}   [{TN_BLUE}]lake[/]  {state['lake']}\n"
                        f"[{TN_BLUE}]session[/]  {state['session_id']} ({len(messages) - 1} msgs)\n"
                        f"[{TN_BLUE}]memory[/]   {', '.join(mem_sources) if mem_sources else 'none'}\n"
                        f"[{TN_BLUE}]cwd[/]      {esc(str(Path.cwd()))}\n"
                        f"[{TN_BLUE}]keys[/]     " + ", ".join(f"{k}({len(v)})" for k, v in load_key_pools().items()) + "\n"
                        f"[{TN_BLUE}]tokens[/]   \u2191 {fmt_tok(state['in_tok'])} ({pct}% of {fmt_tok(limit)})  \u2193 {fmt_tok(state['out_tok'])}  \u00b7  {state['tps']} t/s"
                    )
                    continue

                if cmd == "quota":
                    pools = load_key_pools()
                    now_m = time.monotonic()
                    t_lbl = TIER_LABELS.get(state.get("active_tier", 2), "T2")
                    con.print(f"[{TN_BLUE}]active[/]   [{t_lbl}] ({state.get('tier_mode', 'auto')}) -> {esc(provider)} ? {esc(model_id)}")
                    for base, bucket in pools.items():
                        prov_n = next((k for k, v in PROVIDER_KEY_ENV.items() if v == base), base)
                        ready_n = sum(1 for k in bucket if not _is_cooled(("key", prov_n, k)))
                        cooled_items = []
                        for ck, exp in COOLDOWN_UNTIL.items():
                            if exp > now_m and len(ck) >= 2 and ck[1] == prov_n:
                                rem = int(exp - now_m)
                                tag = ck[2] if ck[0] == "model" else "key"
                                cooled_items.append(f"{tag}:{rem}s")
                        c_note = f"  [{TN_YELLOW}]cooling: " + ", ".join(cooled_items[:4]) + "[/]" if cooled_items else ""
                        con.print(f"  [{TN_GREEN}]{base:<20}[/] {ready_n}/{len(bucket)} ready{c_note}")
                    ol = _oh.discover_ollama_model(ttl=5.0)
                    con.print(f"[{TN_BLUE}]ollama[/]   {ol if ol else 'not running'}   [{TN_BLUE}]undo stack[/] {SNAPSHOT.undo_depth} turn(s)")
                    note_scroll(state, len(pools) + 4, anim)
                    continue

                if cmd == "keys":
                    pools = load_key_pools()
                    note_scroll(state, len(pools) + 2, anim)
                    if not pools:
                        con.print(f"[{TN_MUTED}]no keys in {KEY_FILE}[/]")
                    else:
                        for base, bucket in pools.items():
                            act = (KEY_IDX.get(base, 0) % len(bucket)) + 1
                            con.print(f"  [{TN_GREEN}]{base:<22}[/] {len(bucket)} key(s)  [{TN_MUTED}]active #{act}[/]")
                    continue

                if cmd == "key":
                    tokens = arg.split()
                    target_prov = provider
                    target_slot = None
                    if len(tokens) == 1:
                        tok = tokens[0].lower()
                        if tok in PROVIDER_KEY_ENV:
                            target_prov = tok
                        elif tok.isdigit():
                            target_slot = int(tok) - 1
                        elif tok != "next":
                            con.print(f"[{TN_MUTED}]use: /key [next | <num> | <provider> <num>][/]")
                            continue
                    elif len(tokens) >= 2 and tokens[0].lower() in PROVIDER_KEY_ENV and tokens[1].isdigit():
                        target_prov = tokens[0].lower()
                        target_slot = int(tokens[1]) - 1
                    rot = rotate_key(target_prov, None, target_slot)
                    if not rot:
                        con.print(f"[{TN_MUTED}]only 1 (or 0) key available for {target_prov}[/]")
                    else:
                        new_k, slot_i, slot_n = rot
                        if target_prov == provider:
                            api_key = new_k
                            reset_client(base_url, api_key)
                        con.print(f"[{TN_GREEN}]key -> {target_prov} #{slot_i + 1}/{slot_n}[/]")
                    note_scroll(state, 2, anim)
                    continue

                if cmd == "resume":
                    saved = list_sessions()
                    if not saved:
                        con.print(f"[{TN_MUTED}]no saved sessions yet.[/]")
                        continue
                    note_scroll(state, len(saved) + 2, anim)
                    for idx, d in enumerate(saved, 1):
                        first = next((str(m.get("content", ""))[:50] for m in d.get("messages", []) if m.get("role") == "user"), "")
                        con.print(f"  [{TN_BLUE}]{idx}[/]  {d.get('updated', '')}  [{TN_MUTED}]{esc(first)}[/]")
                    anim.pause()
                    try:
                        pick = int(input("  resume #: ").lstrip("\ufeff").strip()) - 1
                        if 0 <= pick < len(saved):
                            d = saved[pick]
                            messages[:] = [{"role": "system", "content": sys_prompt}] + d.get("messages", [])
                            state["session_id"] = d.get("id", state["session_id"])
                            state["in_tok"] = int(d.get("in_tok", 0))
                            state["out_tok"] = int(d.get("out_tok", 0))
                            con.print(f"[{TN_GREEN}]resumed:[/] {state['session_id']} ({len(messages) - 1} msgs)")
                    except Exception:
                        con.print(f"[{TN_MUTED}]cancelled.[/]")
                    finally:
                        anim.resume()
                    continue

                if cmd == "mode":
                    if admin:
                        con.print(f"[{TN_RED}]admin mode stays manual.[/]")
                    elif not arg:
                        idx = MODE_ORDER.index(state["mode"])
                        state["mode"] = MODE_ORDER[(idx + 1) % len(MODE_ORDER)]
                        con.print(f"[{MODE_META[state['mode']][1]}]{MODE_META[state['mode']][0]}[/]")
                    elif arg.lower() in ("manual", "edits", "acceptedits", "auto"):
                        mapped = "edits" if arg.lower() == "acceptedits" else arg.lower()
                        state["mode"] = mapped
                        con.print(f"[{MODE_META[mapped][1]}]{MODE_META[mapped][0]}[/]")
                    else:
                        con.print(f"[{TN_MUTED}]use: /mode manual | edits | auto (or Shift+Tab / Alt+M)[/]")
                    note_scroll(state, 2, anim)
                    continue

                if cmd == "clear":
                    messages[:] = [{"role": "system", "content": sys_prompt}]
                    state["in_tok"] = 0
                    state["out_tok"] = 0
                    state["tps"] = 0
                    state["session_id"] = time.strftime("%Y%m%d-%H%M%S")
                    set_mood(state, "idle", 0.0)
                    draw_banner_scene(anim, BANNER_FILE, state)
                    continue

                if cmd == "compact":
                    if len(messages) <= 7:
                        con.print(f"[{TN_MUTED}]nothing to compact ({len(messages) - 1} msgs).[/]")
                        continue
                    set_mood(state, "thinking", 30.0)
                    sp = ClaudeSpinner().start()
                    summary = summarize_messages(get_client(), model_id, messages[1:-4])
                    sp.stop()
                    set_mood(state, "idle", 0.0)
                    if summary:
                        messages[:] = (
                            [messages[0], {"role": "system", "content": f"Summary of earlier chat:\n{summary}"}]
                            + messages[-4:]
                        )
                        con.print(f"[{TN_GREEN}]compacted with AI summary -> {len(messages) - 1} msgs.[/]")
                    else:
                        messages[:] = [messages[0]] + messages[-6:]
                        con.print(f"[{TN_YELLOW}]summary failed; trimmed to last 6 msgs.[/]")
                    note_scroll(state, 2, anim)
                    save_session(state["session_id"], provider, model_id, messages, state)
                    continue

                if cmd == "model":
                    if not arg:
                        note_scroll(state, 4, anim)
                        con.print(f"[{TN_BLUE}]current:[/] {provider} \u00b7 {model_id}")
                        con.print(f"[{TN_MUTED}]aliases:[/] " + ", ".join(ALIASES.keys()))
                        con.print(f"[{TN_MUTED}]direct:[/]  gemini:<id>  openai:<id>  groq:<id>  ds:<id>  ollama:<id>")
                        continue
                    keys = load_keys()
                    np, nurl, nkey, nid = resolve_provider(arg, keys)
                    if np != "ollama" and not nkey:
                        con.print(f"[err]missing key for {np} in {KEY_FILE}[/]")
                        continue
                    provider, base_url, api_key, model_id = np, nurl, nkey, nid
                    state["manual_model"] = True
                    reset_client(base_url, api_key)
                    use_stream_opts = True
                    note_scroll(state, 2, anim)
                    con.print(f"[{TN_GREEN}]switched:[/] {provider} \u00b7 {model_id}")
                    continue

                if cmd in skills:
                    _prompt_body = skills[cmd]
                    if "$ARGUMENTS" in _prompt_body:
                        _prompt_body = _prompt_body.replace("$ARGUMENTS", arg)
                    elif arg:
                        _prompt_body = f"{_prompt_body}\n\nArguments: {arg}"
                    run_turn(_prompt_body)
                    continue

                con.print(f"[{TN_MUTED}]unknown command. try /help[/]")
                note_scroll(state, 2, anim)
                continue

            run_turn(text)
    finally:
        set_term_status("bb", busy=False)
        anim.stop()


if __name__ == "__main__":
    main()