import math
import re
import shutil
import sys
import threading
import time
from pathlib import Path

TERM_LOCK = threading.Lock()
LAKE_SCENES = ("skate", "hockey", "fish", "kite")
MOODS = ("idle", "thinking", "pout", "happy", "blush")
_ANIM_START = time.monotonic()

_BRAILLE_BIT = (
    (0x01, 0x08),
    (0x02, 0x10),
    (0x04, 0x20),
    (0x40, 0x80),
)

_C_SLATE = (86, 95, 137)
_C_DIM = (68, 76, 112)
_C_PINE = (118, 158, 128)
_C_BLUE = (122, 162, 247)
_C_CYAN = (125, 207, 255)
_C_PURPLE = (187, 154, 247)
_C_SNOW = (192, 202, 245)
_C_GOLD = (224, 175, 104)
_C_CORAL = (247, 118, 142)

# Exact eye / cheek zones on the 14x30 Braille portrait (+ 3-col empty gutter cols 30..32)
_LEFT_EYE = {(r, c) for r in (6, 7, 8) for c in range(4, 10)} | {(9, c) for c in range(5, 9)}
_RIGHT_EYE = {(r, c) for r in (3, 4, 5) for c in range(18, 25)} | {(6, c) for c in range(19, 24)}
_LEFT_IRIS = {(7, 5), (7, 6), (7, 7), (7, 8), (8, 5), (8, 6), (8, 7), (8, 8)}
_RIGHT_IRIS = {(4, 19), (4, 20), (4, 21), (4, 22), (4, 23), (5, 19), (5, 20), (5, 21), (5, 22), (5, 23)}
_LEFT_CHEEK = {(9, c) for c in range(2, 6)} | {(10, c) for c in range(2, 5)}
_RIGHT_CHEEK = {(7, c) for c in range(22, 27)} | {(8, c) for c in range(22, 26)}

_RE_POUT = re.compile(
    r"\b(stupid|idiot|dumb|useless|hate you|shut up|stfu|sucks?|trash|garbage|"
    r"annoying|bad bot|wtf|bruh|moron|crap|worst|terrible|lame|ugly|stop being|shut it)\b",
    re.IGNORECASE,
)
_RE_BLUSH = re.compile(
    r"\b(cute|kawaii|adorable|pretty|handsome|gorgeous|love you|ily|good job|good boy|good girl|"
    r"nice work|great job|well done|amazing|awesome|brilliant|genius|smart|clever|best|"
    r"goated|proud of you|sweet|thank you|thanks|tysm|appreciate|wonderful|perfect|lovely)\b",
    re.IGNORECASE,
)

_BANNER_CACHE: dict[Path, list[str]] = {}


def get_banner_lines(banner_file: Path) -> list[str]:
    if banner_file not in _BANNER_CACHE:
        raw = banner_file.read_text(encoding="utf-8").rstrip().splitlines() if banner_file.exists() else []
        _BANNER_CACHE[banner_file] = [ln.ljust(30)[:30] for ln in raw[:14]]
    return _BANNER_CACHE[banner_file]


def set_mood(state: dict, mood: str, duration: float = 0.0):
    state["mood"] = mood
    state["mood_until"] = (time.monotonic() + duration) if duration > 0 else 0.0


def current_mood(state: dict) -> str:
    m = state.get("mood", "idle")
    until = state.get("mood_until", 0.0)
    if m != "idle" and until > 0 and time.monotonic() >= until:
        state["mood"] = "idle"
        state["mood_until"] = 0.0
        return "idle"
    return m


def detect_prompt_mood(text: str) -> str | None:
    if _RE_POUT.search(text):
        return "pout"
    if _RE_BLUSH.search(text):
        return "blush"
    return None


def render_face_rows(banner_file: Path, mood: str, t_now: float) -> list[str]:
    """Render 14x33 portrait (cols 0..29 face + cols 30..32 empty air for floating anime marks)."""
    base_lines = get_banner_lines(banner_file)
    if not base_lines:
        return []

    h = len(base_lines)
    w = 33
    grid = [list(ln + "   ") for ln in base_lines]

    c_base = (122, 162, 247)
    c_cool = (110, 174, 248)
    c_white = (248, 250, 255)
    c_cyan = (125, 207, 255)
    c_purp = (187, 154, 247)
    c_gold = (255, 222, 108)
    c_green = (158, 206, 106)
    c_pink = (255, 114, 158)
    c_coral = (247, 118, 142)
    c_dim = (72, 82, 122)

    cols = [[c_base for _ in range(w)] for _ in range(h)]
    pulse = 0.5 + 0.5 * math.sin(t_now * 4.5)
    fast_pulse = 0.5 + 0.5 * math.sin(t_now * 8.0)

    c_iris_deep = (64, 96, 186)
    c_hi = (148, 186, 255)
    c_shade = (96, 134, 224)

    def put_ch(r: int, c: int, ch: str, col: tuple[int, int, int]):
        if 0 <= r < h and 0 <= c < w:
            grid[r][c] = ch
            cols[r][c] = col

    # Organic blink schedule over 18s (varied intervals + natural double-blink)
    ph = t_now % 18.0
    blink_lvl = 0  # 0=open, 1=half-lid, 2=closed
    for b_start, b_end in ((3.40, 3.74), (8.10, 8.44), (12.60, 12.94), (16.10, 16.38), (16.56, 16.84)):
        if b_start <= ph <= b_end:
            mid_dist = abs(ph - (b_start + b_end) * 0.5)
            blink_lvl = 2 if mid_dist < 0.095 else 1
            break

    # Gentle synced gaze drift: centered mostly, brief natural glances left/right
    if mood == "idle":
        for r in range(h):
            for c in range(30):
                sh = math.sin(t_now * 1.4 + r * 0.35 + c * 0.15)
                if sh > 0.68:
                    cols[r][c] = c_hi
                elif sh < -0.72:
                    cols[r][c] = c_shade

    if mood == "idle" and blink_lvl == 2:
        for c in range(4, 10):
            put_ch(6, c, " ", c_base)
            put_ch(7, c, " ", c_base)
            put_ch(8, c, "\u28c0" if c in (4, 9) else "\u28e4", c_cyan)
        for c in range(18, 25):
            put_ch(3, c, " ", c_base)
            put_ch(4, c, " ", c_base)
            put_ch(5, c, "\u28c0" if c in (18, 24) else "\u28e4", c_cyan)

    elif mood == "idle" and blink_lvl == 1:
        for c in range(4, 10):
            put_ch(6, c, " ", c_base)
            put_ch(7, c, "\u28e4", c_dim)
            cols[8][c] = c_cyan
        for c in range(18, 25):
            put_ch(3, c, " ", c_base)
            put_ch(4, c, "\u28e4", c_dim)
            cols[5][c] = c_cyan

    elif mood == "idle":
        # Natural gaze offset (-1 left, 0 center, +1 right)
        gaze_ph = t_now % 14.0
        dx = -1 if (4.5 <= gaze_ph < 6.0) else (1 if (10.2 <= gaze_ph < 11.7) else 0)

        # Deep glossy iris backdrop + shimmering lower rim
        for (r, c) in _LEFT_IRIS | _RIGHT_IRIS:
            cols[r][c] = c_iris_deep
        for c in (5, 6, 7, 8):
            cols[8][c] = c_cyan if (c + int(t_now * 3)) % 2 == 0 else c_purp
        for c in (19, 20, 21, 22, 23):
            cols[5][c] = c_cyan if (c + int(t_now * 3)) % 2 == 0 else c_purp

        # Crisp twin catchlights tracking gaze together
        main_gl = "\u2726" if fast_pulse > 0.6 else "\u28ff"
        put_ch(7, 6 + dx, main_gl, c_white)
        put_ch(7, 7 + dx, "\u28f7" if pulse > 0.4 else "\u28ff", c_cyan)
        put_ch(8, 5 + dx, "\u28eb", c_white if pulse > 0.35 else c_cyan)
        put_ch(8, 8 + dx, "\u2727" if pulse > 0.55 else "\u28ef", c_gold if pulse > 0.7 else c_white)

        put_ch(4, 21 + dx, main_gl, c_white)
        put_ch(4, 22 + dx, "\u28f7" if pulse > 0.4 else "\u28ff", c_cyan)
        put_ch(5, 20 + dx, "\u28eb", c_white if pulse > 0.35 else c_cyan)
        put_ch(5, 23 + dx, "\u2727" if pulse > 0.55 else "\u28ef", c_gold if pulse > 0.7 else c_white)

        # Subtle warm lip highlight + soft corner sparkle
        cols[10][6] = c_hi
        if math.sin(t_now * 2.5) > 0.62:
            put_ch(2, 30, "\u2727", c_cyan)

    elif mood == "thinking":
        # "Hmmm..." half-narrowed eyes glancing upward + floating thought dots & "?" in empty air
        for r in range(h):
            for c in range(30):
                cols[r][c] = c_cool
        # Half-lidded upper brow/lid
        for c in range(4, 10):
            put_ch(6, c, "\u28e4", c_dim)
            put_ch(7, c, " ", c_cool)
            put_ch(8, c, "\u2836" if c in (7, 8) else "\u2800", c_white if c == 8 else c_cyan)
        put_ch(7, 8, "\u28ff", c_white)
        for c in range(18, 25):
            put_ch(3, c, "\u28e4", c_dim)
            put_ch(4, c, " ", c_cool)
            put_ch(5, c, "\u2836" if c in (22, 23) else "\u2800", c_white if c == 23 else c_cyan)
        put_ch(4, 23, "\u28ff", c_white)
        # Thought bubbles rising into clean gutter cols 30..32
        step = int(t_now * 2.6) % 4
        if step >= 1:
            put_ch(4, 30, "\u00b7", c_cyan)
        if step >= 2:
            put_ch(3, 31, "o", c_cyan)
        put_ch(1, 32, "?" if step >= 3 else "\u00b7", c_white if step >= 3 else c_purp)

    elif mood == "pout":
        # Cute annoyed pout: angled glare lids, coral puffed cheeks, pinched mouth, pulsing anger mark!
        for c in range(4, 10):
            put_ch(6, c, "\u28e0" if c >= 7 else "\u28c4", c_coral)
            put_ch(7, c, " ", c_dim)
            put_ch(8, c, "\u28ff" if c in (6, 7) else "\u2800", c_coral if c == 6 else c_white)
        for c in range(18, 25):
            put_ch(3, c, "\u28c4" if c <= 20 else "\u28e0", c_coral)
            put_ch(4, c, " ", c_dim)
            put_ch(5, c, "\u28ff" if c in (20, 21) else "\u2800", c_coral if c == 21 else c_white)
        # Puffed coral/pink cheeks
        for (r, c) in _LEFT_CHEEK | _RIGHT_CHEEK:
            cols[r][c] = c_coral if (r + c) % 2 == 0 else c_pink
        # Small pinched pout mouth
        put_ch(10, 5, "\u28e0", c_coral)
        put_ch(10, 6, "\u28c0", c_coral)
        # Bold anime 4-corner anger cross-vein pulsing in open air (cols 30..32)
        ac = c_coral if int(t_now * 5) % 2 == 0 else c_white
        put_ch(1, 30, "\u2518", ac)
        put_ch(1, 32, "\u2514", ac)
        put_ch(2, 30, "\u2510", ac)
        put_ch(2, 32, "\u250c", ac)

    elif mood == "happy":
        # Bold classic anime joyful smiling eye arches (^ ^) + rosy cheeks + rising sparkles!
        for c in range(4, 10):
            put_ch(6, c, " ", c_base)
            put_ch(8, c, " ", c_base)
        put_ch(7, 4, "\u28c0", c_cyan)
        put_ch(7, 5, "\u2870", c_gold)
        put_ch(7, 6, "\u281b", c_white)
        put_ch(7, 7, "\u281b", c_white)
        put_ch(7, 8, "\u28e6", c_gold)
        put_ch(7, 9, "\u28c0", c_cyan)

        for c in range(18, 25):
            put_ch(3, c, " ", c_base)
            put_ch(5, c, " ", c_base)
        put_ch(4, 18, "\u28c0", c_cyan)
        put_ch(4, 19, "\u2870", c_gold)
        put_ch(4, 20, "\u281b", c_white)
        put_ch(4, 21, "\u281b", c_white)
        put_ch(4, 22, "\u281b", c_white)
        put_ch(4, 23, "\u28e6", c_gold)
        put_ch(4, 24, "\u28c0", c_cyan)

        # Warm glowing cheeks
        for (r, c) in _LEFT_CHEEK | _RIGHT_CHEEK:
            cols[r][c] = c_pink if (r + c) % 2 == 0 else c_gold
        # Bursting gold/green sparkles in empty air (cols 30..32)
        sp_pts = [(1, 30), (3, 32), (0, 31), (5, 31), (2, 31)]
        for i, (sr, sc) in enumerate(sp_pts):
            if math.sin(t_now * 5.5 + i * 1.5) > -0.1:
                put_ch(sr, sc, "\u2726" if i % 2 == 0 else "\u2727", c_gold if i % 3 else c_green)

    elif mood == "blush":
        # Anime embarrassed / flustered: vivid glowing /// pink stripes on BOTH cheeks, shy glittering eyes, pulsing heart!
        for (r, c) in _LEFT_IRIS | _RIGHT_IRIS:
            tw = math.sin(t_now * 8.0 + r * 1.8 + c * 1.2)
            cols[r][c] = c_white if tw > 0.45 else (c_pink if tw > -0.15 else c_cyan)
        put_ch(7, 6, "\u2726" if fast_pulse > 0.5 else "\u28ff", c_white)
        put_ch(7, 7, "\u28ff", c_pink)
        put_ch(4, 21, "\u2726" if fast_pulse > 0.5 else "\u28ff", c_white)
        put_ch(4, 22, "\u28ff", c_pink)
        # Clear cheek hair dots slightly so hot-pink /// blush bars pop with 100% contrast!
        bcol = c_pink if pulse > 0.25 else c_coral
        for c in range(1, 6):
            put_ch(9, c, "/" if c in (2, 3, 4) else " ", bcol)
            put_ch(10, c, "/" if c in (1, 2, 3) else "\u2800", bcol)
        for c in range(22, 27):
            put_ch(7, c, "/" if c in (23, 24, 25) else " ", bcol)
            put_ch(8, c, "/" if c in (22, 23, 24) else "\u2800", bcol)
        # Pulsing pink heart + shy sparkle floating in clean gutter cols 30..32
        hcol = c_pink if int(t_now * 5.0) % 2 == 0 else c_white
        put_ch(1, 31, "\u2665", hcol)
        if pulse > 0.45:
            put_ch(3, 30, "\u2727", c_pink)
            put_ch(0, 32, "\u2726", c_coral)

    out: list[str] = []
    for r in range(h):
        parts: list[str] = []
        last_c = None
        for c in range(w):
            ch = grid[r][c]
            if ch == " ":
                parts.append(" ")
            else:
                col = cols[r][c]
                if col != last_c:
                    parts.append(f"\x1b[38;2;{col[0]};{col[1]};{col[2]}m")
                    last_c = col
                parts.append(ch)
        if last_c is not None:
            parts.append("\x1b[0m")
        out.append("".join(parts))
    return out


def render_lake_rows(w: int, lake_mode: str, t_now: float) -> list[str]:
    """Full-width transparent 2x4 Braille frozen lake (vector-proportioned, unstretched)."""
    rows_n = 14
    pw = w * 2
    ph = rows_n * 4
    scene = lake_mode if lake_mode in LAKE_SCENES else LAKE_SCENES[int(t_now // 16) % len(LAKE_SCENES)]

    bits = [[0] * w for _ in range(rows_n)]
    ccol: list[list[tuple[int, int, int] | None]] = [[None] * w for _ in range(rows_n)]
    cpri = [[0] * w for _ in range(rows_n)]

    def px(x: int, y: int, col: tuple[int, int, int], pri: int = 1):
        if 0 <= x < pw and 0 <= y < ph:
            cx, rx = x >> 1, x & 1
            cy, ry = y >> 2, y & 3
            bits[cy][cx] |= _BRAILLE_BIT[ry][rx]
            if pri >= cpri[cy][cx]:
                cpri[cy][cx] = pri
                ccol[cy][cx] = col

    def line(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int], pri: int = 1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            px(x0 + round((x1 - x0) * (i / steps)), y0 + round((y1 - y0) * (i / steps)), col, pri)

    def circle(cx: int, cy: int, r: int, col: tuple[int, int, int], pri: int = 2, fill: bool = True):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if (fill and d2 <= r * r) or (not fill and abs(d2 - r * r) <= r):
                    px(cx + dx, cy + dy, col, pri)

    mx, my = max(14, int(pw * 0.80)), 9

    for x in range(0, pw, 2):
        ay = int(7 + math.sin(x * 0.065 + t_now * 0.65) * 3.0 + math.cos(x * 0.032 - t_now * 0.35) * 1.5)
        if (x - mx) ** 2 + (ay - my) ** 2 > 49:
            acol = _C_CYAN if math.sin(x * 0.048 - t_now * 0.3) > 0 else _C_PURPLE
            px(x, ay, acol, 1)
            if (x + int(t_now * 3)) % 4 == 0:
                px(x + 1, ay + 1, acol, 1)

    star_fracs = [
        (0.06, 4), (0.15, 10), (0.25, 5), (0.36, 12), (0.45, 4),
        (0.54, 9), (0.63, 3), (0.71, 13), (0.89, 5), (0.95, 10),
        (0.11, 15), (0.50, 7), (0.68, 6),
    ]
    for i, (fx, sy) in enumerate(star_fracs):
        sx = int(pw * fx)
        if (sx - mx) ** 2 + (sy - my) ** 2 > 36:
            if math.sin(t_now * (1.7 + (i % 3) * 0.6) + i * 2.0) > -0.2:
                px(sx, sy, _C_SNOW, 2)

    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 16 and (dx - 2) ** 2 + (dy + 1) ** 2 > 13:
                px(mx + dx, my + dy, _C_SNOW, 3)

    peaks = [(0.14, 9.0, 0.42), (0.38, 7.5, 0.44), (0.60, 11.5, 0.38), (0.84, 8.5, 0.43)]
    if pw >= 150:
        peaks.append((0.95, 6.0, 0.45))
    prev_my = None
    for x in range(pw):
        lift = 0.0
        for pf, ph_pk, slope in peaks:
            lift = max(lift, ph_pk - abs(x - pw * pf) * slope)
        ridge = int(27 - lift)
        if prev_my is not None:
            line(x - 1, prev_my, x, ridge, _C_SLATE, 1)
        else:
            px(x, ridge, _C_SLATE, 1)
        if ridge < 21 and x % 2 == 0:
            px(x, ridge + 1, _C_SNOW, 1)
        prev_my = ridge

    for x in range(pw):
        if x % 3 != 0 or x % 2 == 0:
            px(x, 31, _C_SLATE, 1)

    def draw_pine(tx: int, base_y: int, ht: int):
        for i in range(ht):
            yy = base_y - i
            sp = (ht - i) // 3
            if sp == 0:
                px(tx, yy, _C_SNOW, 2)
            else:
                px(tx - sp, yy, _C_PINE, 2)
                px(tx + sp, yy, _C_PINE, 2)
                if i % 3 == 0:
                    line(tx - sp, yy, tx + sp, yy, _C_PINE, 1)
        px(tx, base_y + 1, _C_SLATE, 1)

    draw_pine(6, 30, 11)
    draw_pine(13, 30, 8)
    if pw >= 112:
        draw_pine(int(pw * 0.47), 30, 9)
        draw_pine(int(pw * 0.51), 30, 7)
    if pw >= 74:
        draw_pine(pw - 8, 30, 11)
        draw_pine(pw - 15, 30, 7)

    cx = max(20, min(int(pw * 0.22), pw - 36))
    line(cx - 2, 25, cx + 5, 20, _C_SNOW, 2)
    line(cx + 5, 20, cx + 12, 25, _C_SNOW, 2)
    line(cx, 25, cx, 30, _C_SLATE, 2)
    line(cx + 10, 25, cx + 10, 30, _C_SLATE, 2)
    line(cx, 30, cx + 10, 30, _C_SLATE, 2)
    px(cx + 8, 21, _C_SLATE, 2)
    px(cx + 8, 20, _C_SLATE, 2)
    for si in range(5):
        sy = 18 - int((t_now * 2.2 + si * 2.4) % 10)
        sx = cx + 8 + int(math.sin(t_now * 1.4 + si * 1.1) * 2.0) + (18 - sy) // 2
        if (si + int(t_now * 3)) % 2 == 0:
            px(sx, sy, _C_SLATE, 1)
    if math.sin(t_now * 4.7) > -0.85:
        for wy in range(26, 29):
            for wx in range(cx + 4, cx + 7):
                px(wx, wy, _C_GOLD, 4)
        for ry in range(33, 45, 2):
            off = int(math.sin(t_now * 2.4 + ry * 0.5) * 1.2)
            px(cx + 4 + off, ry, _C_GOLD, 2)
            if ry < 41:
                px(cx + 6 + off, ry, _C_GOLD, 1)

    if pw >= 110:
        lx = int(pw * 0.72)
        line(lx, 24, lx, 30, _C_SLATE, 2)
        px(lx + 1, 24, _C_SLATE, 2)
        if math.sin(t_now * 3.8) > -0.8:
            px(lx + 1, 25, _C_GOLD, 4)
            px(lx + 1, 34, _C_GOLD, 1)
            px(lx + 1, 38, _C_GOLD, 1)

    if pw >= 80:
        smx = pw - 24
        circle(smx, 29, 2, _C_SNOW, 3, fill=False)
        circle(smx, 25, 1, _C_SNOW, 3, fill=True)
        px(smx + 2, 25, _C_CORAL, 4)
        line(smx - 1, 27, smx + 1, 27, _C_CORAL, 4)

    for i in range(max(12, pw // 8)):
        rx = (i * 19 + int(t_now * 1.4)) % pw
        ry = 34 + (i * 7) % 19
        if math.sin(t_now * 2.0 + i * 1.9) > 0.15:
            line(rx, ry, min(pw - 1, rx + 2), ry, _C_DIM if i % 2 else _C_CYAN, 1)

    def draw_person(x: int, y: int, jacket: tuple[int, int, int], scarf: tuple[int, int, int], d: int, stride: int):
        circle(x, y - 6, 1, _C_SNOW, 4, fill=True)
        line(x, y - 4, x, y - 1, jacket, 4)
        px(x - d, y - 4, scarf, 4)
        px(x - d * 2, y - 4 + (stride % 2), scarf, 3)
        px(x - d * 3, y - 3, scarf, 2)
        line(x, y - 1, x + (2 if stride % 2 == 0 else -1), y + 2, jacket, 4)
        line(x, y - 1, x + (-2 if stride % 2 == 0 else 2), y + 2, jacket, 4)
        px(x + (2 if stride % 2 == 0 else -1), y + 3, _C_CYAN, 3)

    if scene == "skate":
        mid = pw * 0.50
        amp = max(14.0, pw * 0.34)
        s1x = int(mid + math.sin(t_now * 0.65) * amp)
        s1y = int(41 + math.sin(t_now * 1.3) * 2.5)
        d1 = 1 if math.cos(t_now * 0.65) >= 0 else -1
        for k in range(2, 14, 2):
            px(s1x - d1 * k, s1y + 3 + (1 if k > 7 else 0), _C_CYAN, 2)
        draw_person(s1x, s1y, _C_BLUE, _C_CORAL, d1, int(t_now * 4))

        s2x = int(mid + math.sin(t_now * 0.52 + 2.4) * (amp - 5))
        s2y = int(49 + math.cos(t_now * 1.04) * 2.0)
        d2 = 1 if math.cos(t_now * 0.52 + 2.4) >= 0 else -1
        for k in range(2, 12, 2):
            px(s2x - d2 * k, s2y + 3, _C_PURPLE, 2)
        draw_person(s2x, s2y, _C_PURPLE, _C_GOLD, d2, int(t_now * 4) + 1)

    elif scene == "hockey":
        gl, gr = max(10, int(pw * 0.14)), min(pw - 10, int(pw * 0.88))
        line(gl, 39, gl, 48, _C_SNOW, 3); line(gl, 39, gl + 2, 39, _C_CORAL, 3)
        line(gr, 39, gr, 48, _C_SNOW, 3); line(gr - 2, 39, gr, 39, _C_BLUE, 3)
        span = max(12, gr - gl - 14)
        pkx = gl + 7 + int((math.sin(t_now * 1.35) * 0.5 + 0.5) * span)
        pky = 45 + int(math.cos(t_now * 2.0) * 2.0)
        p1x = max(gl + 4, min(gr - 6, pkx - 6))
        p2x = max(gl + 4, min(gr - 6, pkx + 6))
        draw_person(p1x, pky - 2, _C_BLUE, _C_CYAN, 1, int(t_now * 6))
        line(p1x + 1, pky - 3, pkx - 1, pky + 1, _C_SNOW, 3)
        draw_person(p2x, pky - 2, _C_PURPLE, _C_GOLD, -1, int(t_now * 6) + 1)
        line(p2x - 1, pky - 3, pkx + 1, pky + 1, _C_SNOW, 3)
        px(pkx, pky + 1, _C_GOLD, 4); px(pkx + 1, pky + 1, _C_GOLD, 4)

    elif scene == "fish":
        fx = max(24, int(pw * 0.56))
        circle(fx, 36, 1, _C_SNOW, 4, fill=True)
        line(fx, 38, fx, 42, _C_BLUE, 4)
        px(fx - 1, 38, _C_CORAL, 4)
        line(fx - 1, 43, fx + 2, 43, _C_SLATE, 3)
        px(fx - 6, 42, _C_GOLD, 4)
        if math.sin(t_now * 5.0) > -0.5:
            px(fx - 8, 42, _C_GOLD, 2); px(fx - 4, 42, _C_GOLD, 2)
        line(fx + 1, 38, fx + 7, 36, _C_GOLD, 3)
        bob = 1 if int(t_now * 3) % 4 == 0 else 0
        line(fx + 7, 37, fx + 7, 43 + bob, _C_SNOW, 2)
        px(fx + 7, 44 + bob, _C_CORAL, 4)
        for dx in range(-4, 5):
            px(fx + 8 + dx, 45, _C_CYAN, 2)
            px(fx + 8 + dx, 47, _C_CYAN, 2)
        ph_t = t_now % 4.5
        if ph_t < 0.85:
            fprog = ph_t / 0.85
            fjx = fx + 6 + int(fprog * 5)
            fjy = 44 - int(math.sin(fprog * math.pi) * 6)
            px(fjx, fjy, _C_GOLD, 4); px(fjx + 1, fjy, _C_SNOW, 4)

    else:
        bx = max(20, int(pw * 0.42))
        draw_person(bx, 45, _C_BLUE, _C_CORAL, 1, 0)
        kx = bx + 22 + int(math.sin(t_now * 1.0) * 6)
        ky = 14 + int(math.cos(t_now * 1.4) * 3)
        line(bx + 1, 41, kx, ky, _C_SLATE, 1)
        line(kx, ky - 3, kx - 3, ky, _C_GOLD, 4)
        line(kx - 3, ky, kx, ky + 3, _C_CORAL, 4)
        line(kx, ky + 3, kx + 3, ky, _C_GOLD, 4)
        line(kx + 3, ky, kx, ky - 3, _C_CORAL, 4)
        for ti in range(1, 9):
            tx = kx + int(math.sin(t_now * 4.2 + ti * 0.7) * 2.2)
            px(tx, ky + 3 + ti, _C_PURPLE if ti % 2 else _C_GOLD, 3)

    for i in range(max(18, pw // 4)):
        fast = i % 3 == 0
        sx = int((i * 23 + t_now * (2.0 if fast else 0.9) + math.sin(t_now + i) * 1.4) % pw)
        sy = int((i * 11 + t_now * (4.2 if fast else 2.0)) % ph)
        px(sx, sy, _C_SNOW if fast else _C_SLATE, 3 if fast else 1)

    rows: list[str] = []
    for r in range(rows_n):
        parts: list[str] = []
        last_c = None
        for x in range(w):
            b = bits[r][x]
            if b == 0:
                parts.append(" ")
            else:
                c = ccol[r][x] or _C_SNOW
                if c != last_c:
                    parts.append(f"\x1b[38;2;{c[0]};{c[1]};{c[2]}m")
                    last_c = c
                parts.append(chr(0x2800 | b))
        if last_c is not None:
            parts.append("\x1b[0m")
        rows.append("".join(parts))
    return rows


class BannerAnim:
    """Animates the 14x33 expressive Braille portrait + full-width Braille frozen lake."""

    def __init__(self, state: dict, banner_file: Path):
        self._state = state
        self._banner_file = banner_file
        self._stop = threading.Event()
        self._paused = threading.Event()
        self._thread = None

    @property
    def active(self) -> bool:
        return self._thread is not None and self._thread.is_alive() and not self._stop.is_set()

    def pause(self):
        self._paused.set()

    def resume(self):
        self._paused.clear()

    def start(self):
        self.stop()
        self._stop.clear()
        self._paused.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._paused.clear()
        if self._thread and self._thread is not threading.current_thread():
            self._thread.join(timeout=0.35)
        self._thread = None

    def _run(self):
        while not self._stop.is_set():
            if self._paused.is_set():
                self._stop.wait(0.08)
                continue
            t_now = time.monotonic() - _ANIM_START
            mood = current_mood(self._state)
            mode = self._state.get("lake", "auto")
            sz = shutil.get_terminal_size((100, 24))
            cols, lines = sz.columns, sz.lines
            if lines < 18:
                self._stop.wait(0.25)
                continue

            buf = ["\x1b7\x1b[?25l"]
            face_rows = render_face_rows(self._banner_file, mood, t_now)
            for i, fline in enumerate(face_rows):
                buf.append(f"\x1b[{i + 1};1H{fline}")
            if mode != "off" and cols >= 66:
                lake_w = max(26, cols - 35)
                lake_rows = render_lake_rows(lake_w, mode, t_now)
                for i, lline in enumerate(lake_rows):
                    buf.append(f"\x1b[{i + 1};35H{lline}\x1b[K")
            buf.append("\x1b[0m\x1b[?25h\x1b8")
            frame = "".join(buf)

            _enable_win_vt()
            with TERM_LOCK:
                if self._stop.is_set() or self._paused.is_set():
                    continue
                try:
                    sys.stdout.write(frame)
                    sys.stdout.flush()
                except Exception:
                    break
            self._stop.wait(0.15)


def _enable_win_vt():
    import ctypes
    try:
        k32 = ctypes.windll.kernel32
        h = k32.GetStdHandle(-11)
        m = ctypes.c_uint32()
        if k32.GetConsoleMode(h, ctypes.byref(m)) and not (m.value & 4):
            k32.SetConsoleMode(h, m.value | 4)
    except Exception:
        pass


def set_term_status(title: str, busy: bool | None = None):
    """Update terminal tab title and Windows Terminal taskbar progress safely."""
    if not sys.stdout.isatty():
        return
    _enable_win_vt()
    osc = f"\x1b]0;{title}\x07"
    if busy is True:
        osc += "\x1b]9;4;3;0\x07"
    elif busy is False:
        osc += "\x1b]9;4;0;0\x07"
    with TERM_LOCK:
        try:
            sys.stdout.write(osc)
            sys.stdout.flush()
        except Exception:
            pass


def draw_banner_scene(anim: BannerAnim | None, banner_file: Path, state: dict | None = None):
    if anim:
        anim.stop()
    if state is not None:
        state["lake_lines"] = 0
    _enable_win_vt()
    with TERM_LOCK:
        sys.stdout.write("\x1b[2J\x1b[H")
        if banner_file.exists():
            txt = banner_file.read_text(encoding="utf-8").rstrip()
            sys.stdout.write(f"\x1b[38;2;122;162;247m{txt}\x1b[0m\n")
        sys.stdout.write("\x1b[16;1H")
        sys.stdout.flush()
    if anim:
        anim.start()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        bf = Path(__file__).parent / "banner.txt"
        st = {"mood": "idle", "mood_until": 0.0, "lake": "auto", "lake_lines": 0}
        an = BannerAnim(st, bf)
        draw_banner_scene(an, bf, st)
        try:
            for m in MOODS:
                set_mood(st, m, 3.0)
                _enable_win_vt()
                with TERM_LOCK:
                    sys.stdout.write(f"\x1b[16;1H\x1b[38;2;125;207;255m[demo] expression: {m:<10}\x1b[0m\x1b[K\n")
                    sys.stdout.flush()
                time.sleep(2.6)
        finally:
            an.stop()
            sys.stdout.write("\x1b[17;1H\x1b[0m")
            sys.stdout.flush()