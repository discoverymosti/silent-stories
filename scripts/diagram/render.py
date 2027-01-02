"""
Code-drawn scenes for explainer Shorts: turns a scene "spec" (see engine.html and TEMPLATES below) into
a video clip, drawn frame by frame in a headless browser. No picture service is involved, so nothing
can run out, come back broken or drift in style.

Used by pipeline.py (render_scenes); needs the "playwright" package and a Chrome or Chromium browser
(the GitHub runner already has Chrome). The icons are a subset of Lucide (ISC licence, ICONS-LICENSE.txt).

  python scripts/diagram/render.py SPECS.json OUT_DIR     # test: one still per scene, at 60% of 4 seconds

The TECH channel's weekly deep dive is an open notebook made of the same drawings (BookStudio below, book.js).
Its two handwriting fonts are in fonts/ (Open Font License, see LICENSE.txt there).
"""
from __future__ import annotations

import base64
import io
import difflib
import json
import re
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ICONS: dict = json.loads((HERE / "icons.json").read_text(encoding="utf-8"))

# What the storyboard may ask for: template -> its fields, as shown to the AI that plans the scenes.
TEMPLATES = {
    "hero": '{"type":"hero","icon":ICON,"label":"max 4 words","effect":"pulse|scan|spin|shake|glow","mark":"none|check|x"}'
            "  - one big object; scan = being read or analysed, shake = alarm or fault, x = wrong / blocked / myth",
    "stat": '{"type":"stat","value":"20,200","prefix":"","suffix":" km","label":"max 5 words","icon":ICON}'
            "  - one number counting up",
    "flow": '{"type":"flow","nodes":[{"icon":ICON,"label":"max 3 words"}]}'
            "  - 2 to 4 steps in order, a pulse runs through them",
    "signal": '{"type":"signal","from":{"icon":ICON,"label":"max 2 words"},"to":{"icon":ICON,"label":"max 2 words"},'
              '"kind":"wave|beam|dots","label":"max 3 words","blocked":false}'
              "  - something travels from one thing to another (radio = wave, light or data = beam, packets = dots); "
              "blocked = it is stopped on the way",
    "compare": '{"type":"compare","left":{"icon":ICON,"label":"max 2 words","value":"short"},'
               '"right":{"icon":ICON,"label":"max 2 words","value":"short"},"winner":"left|right|none"}'
               "  - two things against each other",
    "equation": '{"type":"equation","a":{"value":"0.067 s","label":"max 3 words"},"op":"×","b":{"value":"300,000 km/s",'
                '"label":"max 3 words"},"result":{"value":"20,200 km","label":"max 3 words"}}'
                "  - a calculation or \"this plus this gives that\"; values may be words",
    "list": '{"type":"list","items":[{"icon":ICON,"text":"max 4 words"}]}'
            "  - 2 to 4 points, one at a time",
    "bars": '{"type":"bars","bars":[{"label":"max 3 words","value":120,"display":"120 Hz"}]}'
            "  - 2 to 4 amounts compared as bars",
    "layers": '{"type":"layers","layers":["top layer","...","bottom layer"],"highlight":1}'
              "  - 3 or 4 layers of something, lifted apart (a screen, a chip, a stack); highlight = index of the one "
              "the line is about, or -1",
    "network": '{"type":"network","center":{"icon":ICON,"label":"max 2 words"},"nodes":[{"icon":ICON,"label":"max 2 words"}],'
               '"direction":"in|out|both"}'
               "  - one hub with 3 to 6 things around it and traffic between them",
    "orbit": '{"type":"orbit","center":{"icon":ICON,"label":"max 3 words"},"icon":ICON,"count":8,"label":"max 4 words"}'
             "  - several of the same thing circling one thing",
    "timeline": '{"type":"timeline","points":[{"when":"1973","label":"max 4 words"}]}'
                "  - 3 or 4 moments in order",
    "words": '{"type":"words","lines":["MAX 3 WORDS","PER LINE"],"accent":1,"icon":ICON}'
             "  - 1 to 3 short lines of big type (a hook, a question, a punchline), at most 16 letters and spaces per line; "
             "accent = index of the line in colour",
    "meter": '{"type":"meter","value":80,"label":"max 5 words","icon":ICON}'
             "  - a percentage filling a ring",
    "inside": '{"type":"inside","outer":{"icon":ICON,"label":"max 2 words"},"inner":[{"icon":ICON,"label":"max 2 words"}]}'
              "  - one thing opened up into its 2 to 4 parts",
    "grid": '{"type":"grid","icon":ICON,"label":"max 4 words","highlight":true}'
            "  - very many of the same thing (pixels, transistors, users); highlight = one stands out",
}
# far above what the AI is asked for: the engine makes long text smaller, and a phrase cut in the middle is nonsense
_LIMITS = {"label": 40, "text": 44, "lines": 40, "layers": 40, "title": 26, "value": 24, "display": 20, "when": 18, "prefix": 10, "suffix": 22, "op": 2}


def _icon(name) -> str:
    """The nearest icon that exists: the AI's name when it is one, else the closest name, else a plain dot."""
    name = "-".join(str(name or "").strip().lower().replace("_", "-").split())
    if name in ICONS:
        return name
    close = difflib.get_close_matches(name, ICONS, n=1, cutoff=0.72)
    if close:
        return close[0]
    for part in name.split("-"):  # "phone-screen" -> "phone"
        if part in ICONS:
            return part
    return "circle-dot"


def _text(v, limit: int) -> str:
    s = " ".join(str(v if v is not None else "").split())
    head = s[:limit + 1].rsplit(" ", 1)  # (+ 1: a word that just fits stays)
    return s if len(s) <= limit or len(head) < 2 else head[0]  # one long word or number is never cut in the middle


def _tidy(o, key: str = ""):
    if isinstance(o, dict):
        return {k: _tidy(v, k) for k, v in o.items()}
    if isinstance(o, list):
        return [_tidy(v, key) for v in o]
    if key == "icon":
        return _icon(o)
    if isinstance(o, str):
        return _text(o, _LIMITS.get(key, 30))
    return o


def clean_spec(spec) -> dict | None:
    """A spec the engine can draw as it stands, or None when the AI's answer can't be used."""
    if not isinstance(spec, dict) or spec.get("type") not in TEMPLATES:
        return None
    s = _tidy(spec)
    t = s["type"]

    if t in ("stat", "meter"):  # "4.8 GB", "~20%", "$240 a year": the number, and what stands around it
        v = s.get("value", "")
        v = str(int(v)) if isinstance(v, float) and v.is_integer() else str(v).strip()
        m = re.fullmatch(r"([^\d-]{0,10})(-?\d[\d,]*(?:\.\d+)?)\s*([^\d]{0,22})", v)
        if m:
            pre, post = str(s.get("prefix") or "").strip(), str(s.get("suffix") or "").strip()
            s["value"] = m[2]
            s["prefix"] = pre if m[1].strip().lower() in pre.lower() else f"{pre} {m[1].strip()}".strip()
            s["suffix"] = post if m[3].strip().lower() in post.lower() else f"{m[3].strip()} {post}".strip()
            percent = s["suffix"].lower() in ("", "%", "percent") and not re.search(r"[$€£¥₹#]", s["prefix"])
            if t == "meter" and (s["prefix"] or not percent or not 0 <= float(m[2].replace(",", "")) <= 100):
                t = s["type"] = "stat"  # the ring can only show 0 to 100 %: anything else is a number as it was written
                s["suffix"] = "%" if percent else s["suffix"]

    def items(key: str, lo: int, hi: int, need: str) -> bool:
        s[key] = [x for x in s.get(key) or [] if isinstance(x, dict) and str(x.get(need, "")).strip()][:hi]
        return len(s[key]) >= lo

    def pair(key: str) -> bool:
        if isinstance(s.get(key), dict) and s[key].get("icon"):
            return True
        return False

    def number(v) -> bool:
        try:
            float(str(v).replace(",", ""))
            return True
        except ValueError:
            return False

    ok = {
        "hero": lambda: bool(s.get("icon")),
        "stat": lambda: number(s.get("value")),
        "flow": lambda: items("nodes", 2, 4, "label"),
        "signal": lambda: pair("from") and pair("to"),
        "compare": lambda: pair("left") and pair("right"),
        "equation": lambda: all(isinstance(s.get(k), dict) and str(s[k].get("value", "")).strip() for k in ("a", "b", "result")),
        "list": lambda: items("items", 2, 4, "text"),
        "bars": lambda: items("bars", 2, 4, "label") and all(number(b.get("value")) for b in s["bars"]),
        "layers": lambda: 3 <= len([x for x in s.get("layers") or [] if str(x).strip()]) <= 4,
        "network": lambda: pair("center") and items("nodes", 3, 6, "icon"),
        "orbit": lambda: pair("center") and bool(s.get("icon")),
        "timeline": lambda: items("points", 3, 4, "when"),
        "words": lambda: 1 <= len([x for x in s.get("lines") or [] if str(x).strip()]) <= 3,
        "meter": lambda: number(s.get("value")),
        "inside": lambda: pair("outer") and items("inner", 2, 4, "icon"),
        "grid": lambda: bool(s.get("icon")),
    }[t]()
    if not ok:
        return None
    if t == "words":
        s["lines"] = [x for x in s["lines"] if str(x).strip()]
    if t == "layers":
        s["layers"] = [x for x in s["layers"] if str(x).strip()]
    s.pop("title", None)  # the pipeline's own captions name the scene
    return s


# ---------------------------------------------------------------- custom scenes (code written for one video)

# Words the drawing code of a custom scene may not contain: everything that reaches outside the canvas (the
# page, the network, timers, new code from text), anything that would make two runs differ, and loops that
# can run for ever. engine.html hides the same objects from the code; this is the first of the two locks.
_BANNED = re.compile(
    r"(?<![.\w])(?:top|parent|self|frames)\b|\b(window|document|globalThis|fetch|XMLHttpRequest|WebSocket|EventSource|navigator|"
    r"location|Function|eval|import|require|constructor|prototype|__proto__|Worker|Image|Blob|URL|postMessage|"
    r"setTimeout|setInterval|requestAnimationFrame|localStorage|sessionStorage|indexedDB|cookie|Date|performance|"
    r"while|do|async|await|yield|new|this|arguments|debugger|canvas|toDataURL|getImageData|putImageData|"
    r"drawImage|createPattern|console)\b|Math\s*\.\s*random|https?:|\\u|\\x|`")
_QUOTED = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"")
# in quotes too: names that open a way out when the code looks something up by text, and g['...'] itself
_BANNED_TEXT = re.compile(r"constructor|prototype|__proto__|canvas|defaultView|ownerDocument|\\u|\\x|https?:|[\w$\])]\[\s*['\"]")
CUSTOM_MAX = 6000


def clean_custom(raw, title: str = "") -> tuple[dict | None, str]:
    """(spec, "") for drawing code the engine may run, or (None, why not)."""
    if not isinstance(raw, dict) or not isinstance(raw.get("code"), str) or not raw["code"].strip():
        return None, "no code"
    code = raw["code"].strip()
    if len(code) > CUSTOM_MAX:
        return None, f"code too long ({len(code)} characters, at most {CUSTOM_MAX})"
    m = _BANNED.search(_QUOTED.sub("''", code)) or _BANNED_TEXT.search(code)  # a label "Context window" is no code
    if m:
        return None, f"not allowed in the code: {m.group(0)!r}"
    if code.count("g.save()") != code.count("g.restore()"):
        return None, "g.save() and g.restore() are not paired"
    spec = {"type": "custom", "code": code,
            "icons": [n for n in dict.fromkeys(str(x).strip() for x in raw.get("icons") or []) if n in ICONS][:12]}
    if title:
        spec["title"] = title
    return spec, ""


def code_words(code: str) -> list[str]:
    """The texts the code writes on screen: its quoted strings, without colours and fonts."""
    found = re.findall(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", code)
    return [s for s in (a or b for a, b in found)
            if s.strip() and s not in ICONS and not re.match(r"^(#[0-9a-fA-F]{3,8}|rgba?\(.*|hsla?\(.*|(?:\w+ )*\d+px\b.*|center|left|right|round|butt|"
                                          r"middle|top|bottom|alphabetic|lighter|source-over|screen|use strict)$", s.strip())]


_SMALL_WORDS = set("a an the and or but of in on at to for from with by per is are was were it its as than that this into your our their".split())

_UNITS = re.compile(r"(?:[KMGT]B|[kMG]?Hz|nm|[cmk]?m|mph|kg|percent|bits?|bytes?|miles?|seconds?|minutes?|hours?|days?|years?|million|billion|watts?|volts?|amps?|times)\b", re.I)


def words_spec(text: str) -> dict:
    """The plain stand-in for a scene the AI gave no usable spec for: its words in big type. A note is shown whole; of a
    long sentence the beginning, up to the end of a clause and never cut in the middle of one ("miles per")."""
    said = str(text).split() or ["..."]
    stop = ".,;:!?\u0964"  # (the last one: the Hindi full stop)
    if len(said) > 10:
        said = said[:next((n for n in range(10, 2, -1) if said[n - 1][-1] in stop), 6)]
        while len(said) > 2 and said[-1].lower() in _SMALL_WORDS:
            said.pop()

    def cost(rows) -> float:  # large letters (no long row), even rows, a new row after a comma, none that ends in "the", and "14 GB" stays together
        wide = [len(" ".join(r)) for r in rows]
        return (max(12, *wide) + 0.3 * (max(wide) - min(wide)) + len(rows) / 2 + 4 * sum(w[-1] in stop for r in rows for w in r[:-1])
                + sum(3 * (r[-1].lower() in _SMALL_WORDS) + 4 * (r[-1][-1].isdigit() and bool(_UNITS.match(after[0]))) for r, after in zip(rows, rows[1:])))

    ways = [[r for r in (said[:i], said[i:j], said[j:]) if r] for i in range(1, len(said) + 1) for j in range(i, len(said) + 1)]
    lines = [" ".join(r).strip(".,;:\"'\u0964") or "..." for r in min(ways, key=cost)]
    return {"type": "words", "lines": lines, "accent": len(lines) - 1}


def _launch(p):
    tries = []
    if os.getenv("DIAGRAM_BROWSER"):
        tries.append({"executable_path": os.environ["DIAGRAM_BROWSER"]})
    tries += [{"channel": "chrome"}, {}, {"executable_path": "/opt/pw-browsers/chromium"}]
    last = None
    for kw in tries:
        try:
            return p.chromium.launch(args=["--no-sandbox"], **kw)
        except Exception as e:  # noqa: BLE001 - whichever browser this machine has
            last = e
    raise RuntimeError(f"no browser to draw with ({str(last)[:200]})")


def _font_urls(fonts_dir: str, devanagari: bool = False) -> dict:
    out = {}
    first = ("NotoSansDevanagari-{}.ttf",) if devanagari else ()  # Hindi: this font has the Latin letters too
    for key, names in (("regular", tuple(f.format("Regular") for f in first) + ("NotoSans-Regular.ttf", "DejaVuSans.ttf")),
                       ("bold", tuple(f.format("Bold") for f in first) + ("NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf"))):
        for folder in filter(None, [fonts_dir, "/usr/share/fonts/truetype/dejavu"]):
            f = next((Path(folder) / n for n in names if (Path(folder) / n).is_file()), None)
            if f:
                out[key] = "data:font/ttf;base64," + base64.b64encode(f.read_bytes()).decode()
                break
    return out


class Studio:
    """One browser page that draws scenes: `with Studio(seed, fonts_dir) as s: s.clip(...)`."""

    def __init__(self, seed: int = 0, fonts_dir: str = "", devanagari: bool = False, look: str = ""):
        self.seed, self.fonts_dir, self.devanagari = seed, fonts_dir, devanagari
        self.look = look or os.getenv("DIAGRAM_LOOK", "neon")  # "notebook": the TECH channel's own look (engine.html)
        self.host = os.getenv("DIAGRAM_HOST", "0") == "1"  # Bit, the channel character, in the corner of every scene

    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        try:
            self.browser = _launch(self._pw)
            self.page = self.browser.new_page(viewport={"width": 1080, "height": 1920})
            self.errors: list[str] = []
            self.page.on("console", lambda m: self.errors.append(m.text) if "error" in m.text.lower() else None)
            self.page.on("pageerror", lambda e: self.errors.append(str(e)))
            self.page.route(re.compile(r"^(https?|wss?|ftp):"), lambda r: r.abort())  # the page never needs the network
            self.page.goto((HERE / "engine.html").as_uri())
            self.cdp = self.page.context.new_cdp_session(self.page)
            self.page.evaluate("o => setup(o)", {"palette": self.seed % 4, "bg": (self.seed // 4) % 3, "icons": ICONS, "look": self.look, "host": self.host,
                                                 "fonts": self._letters()})
        except Exception:
            self._pw.stop()
            raise
        return self

    def _letters(self) -> dict:
        """The font of the labels: in the notebook look the same handwriting as in the deep dive (DIAGRAM_LETTERS=plain: not);
        signs that it lacks come from the computer font ("spare")."""
        plain, hand = _font_urls(self.fonts_dir, self.devanagari), HERE / "fonts" / "marker.woff2"
        if self.look == "notebook" and not self.devanagari and os.getenv("DIAGRAM_LETTERS", "hand") != "plain" and hand.exists():
            url = "data:font/woff2;base64," + base64.b64encode(hand.read_bytes()).decode()
            return {"regular": url, "bold": url, "spare": plain.get("bold") or plain.get("regular")}
        return plain

    def __exit__(self, *exc):
        try:
            self.browser.close()
        finally:
            self._pw.stop()

    def _frame(self, spec: str, u: float, d: float, t0: float, top: int, q: float = 0.95, fade_at: float = 0.0,
               bottom: int = 0) -> bytes:
        """One picture (JPEG) of a scene; spec: its JSON, or the name of a variable of the page that holds it.
        Drawing code that never returns is stopped after 10 seconds, and the page can draw the next scene."""
        try:
            r = self.cdp.send("Runtime.evaluate", {"returnByValue": True, "timeout": 10000, "expression":
                              f"frame({spec},{u!r},{d!r},{t0!r},{top},{q},{fade_at!r},{bottom})"})
        except Exception as e:  # noqa: BLE001 - playwright's own error class
            raise RuntimeError("the code did not finish drawing (a loop that never ends?)" if "terminated" in str(e)
                               else f"the browser did not draw: {str(e)[:160]}") from e
        if "value" not in r.get("result", {}):
            raise RuntimeError(f"no picture: {str(r.get('exceptionDetails'))[:200]}")
        return base64.b64decode(r["result"]["value"])

    def _call(self, expression: str, seconds: int = 20):
        """The value of an expression in the page, also of a promise. Stopped after that many seconds."""
        try:
            r = self.cdp.send("Runtime.evaluate", {"returnByValue": True, "awaitPromise": True, "timeout": seconds * 1000,
                                                   "expression": expression})
        except Exception as e:  # noqa: BLE001 - playwright's own error class
            raise RuntimeError("the code did not finish drawing (a loop that never ends?)" if "terminated" in str(e)
                               else f"the browser did not draw: {str(e)[:160]}") from e
        if r.get("exceptionDetails"):
            raise RuntimeError(f"the page failed: {str((r['exceptionDetails'].get('exception') or {}).get('description') or r['exceptionDetails'])[:200]}")
        return r.get("result", {}).get("value")

    def still(self, spec: dict, u: float, d: float, dest: Path, t0: float = 0.0, top: int = 330, bottom: int = 0) -> None:
        self.page.evaluate("s => prepare(s)", spec)
        dest.write_bytes(self._frame(json.dumps(spec), u, d, t0, top, 0.95, 0.0, bottom))

    def _gray(self, spec: dict, u: float, d: float, t0: float, top: int):
        from PIL import Image
        return Image.open(io.BytesIO(self._frame(json.dumps(spec), u, d, t0, top))).convert("L").resize((270, 480))

    def probe(self, spec: dict, seconds: float, t0: float = 0.0, top: int = 330) -> str:
        """Tries a custom scene on a few frames: "" when it draws cleanly, something visible, moving, inside
        its own part of the screen and fast enough; otherwise what is wrong (the text goes back to the
        writer of the code)."""
        from PIL import ImageChops
        empty = {"type": "custom", "code": "", "icons": [], **({"title": spec["title"]} if spec.get("title") else {})}
        self.errors.clear()
        self.page.evaluate("s => prepare(s)", spec)
        times = [seconds * f for f in (0.0, 0.12, 0.3, 0.5, 0.7, 0.88, 0.99)]
        began = time.time()
        shots = [self._gray(spec, u, seconds, t0, top) for u in times]
        took = (time.time() - began) / len(times)
        if self.errors:
            return f"the code failed: {self.errors[0][:240]}"
        self.page.evaluate("s => prepare(s)", empty)
        blanks = [self._gray(empty, u, seconds, t0, top) for u in times]

        def share(a, b, box) -> float:  # the part of the box where two frames really differ
            diff = ImageChops.difference(a.crop(box), b.crop(box)).point(lambda v: 255 if v > 26 else 0)
            return sum(diff.histogram()[255:]) / max(1, diff.size[0] * diff.size[1])

        y0, y1 = (top + (150 if spec.get("title") else 0)) // 4, 1310 // 4
        zone, below, above = (0, y0, 270, y1), (0, y1 + 10, 270, 480), (0, 0, 270, max(1, (top - 16) // 4))
        if took > 0.2:
            return f"too slow: {took:.2f} s per frame (draw less per frame)"
        for u, shot, blank in zip(times[1:], shots[1:], blanks[1:]):
            if share(shot, blank, below) > 0.004:
                return f"at {u:.1f} s something is drawn below y=1310 (captions go there): keep inside z.top..z.bottom"
            if share(shot, blank, above) > 0.004:
                return f"at {u:.1f} s something is drawn above z.top (the title goes there): keep inside z.top..z.bottom"
        if share(shots[5], blanks[5], zone) < 0.03:
            return "almost nothing is visible near the end of the scene: draw bigger and bolder"
        if share(shots[2], blanks[2], zone) < 0.008:
            return "the screen is still empty after the first third of the scene: start drawing sooner"
        moved = max(share(shots[2], shots[5], zone), share(shots[3], shots[6], zone))
        if os.getenv("PROBE_DEBUG"):
            print(f"probe: seen {share(shots[5], blanks[5], zone):.3f} moved {moved:.3f} took {took:.3f}", file=sys.stderr)
        if moved < 0.25 * share(shots[5], blanks[5], zone):  # the slow zoom alone moves the edges a little
            return "nothing moves: the drawing must change with u"
        return ""

    def clip(self, spec: dict, seconds: float, dest: Path, t0: float = 0.0, top: int = 330, fps: int = 30,
             enc: list[str] | None = None, fade_at: float = 0.0) -> None:
        """The scene as a silent clip of exactly round(seconds * fps) frames; from fade_at seconds on the
        diagram dims, for text the pipeline writes over it."""
        self.errors.clear()
        self.page.evaluate("s => { window.SPEC = s; return prepare(s); }", spec)
        frames = int(round(seconds * fps))
        span = min(seconds, fade_at + 0.7) if fade_at else seconds  # the last scene plays out before the closing line covers it
        ff = subprocess.Popen(
            ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg",
             "-framerate", str(fps), "-i", "-", *(enc or ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p"]),
             "-frames:v", str(frames), str(dest)], stdin=subprocess.PIPE)
        try:
            for f in range(frames):
                ff.stdin.write(self._frame("window.SPEC", f / fps, span, t0, top, 0.93, fade_at))
        except BrokenPipeError as e:
            raise RuntimeError("ffmpeg stopped while the scene was being drawn") from e
        finally:
            try:
                ff.stdin.close()  # also after an error: otherwise ffmpeg waits 5 minutes for the next picture
            except OSError:
                pass
            if ff.wait(timeout=300) != 0:
                raise RuntimeError(f"ffmpeg could not encode {dest.name}")
        if self.errors:
            raise RuntimeError(f"the scene did not draw cleanly: {self.errors[0][:200]}")


class BookStudio(Studio):
    """The TECH channel's weekly deep dive as an open notebook (book.js), 1920 x 1080. Every moment of the film can be
    drawn on its own: `with BookStudio(film, seed, fonts_dir) as s: s.part(n, first, last, dest)`; film: see book.js."""

    def __init__(self, film: dict, seed: int = 0, fonts_dir: str = ""):
        super().__init__(seed, fonts_dir, look="notebook")
        self.film = film

    def __enter__(self):
        super().__enter__()
        try:
            self.page.set_viewport_size({"width": 1920, "height": 1080})
            self.page.add_script_tag(path=str(HERE / "book.js"))
            font = lambda n: "data:font/woff2;base64," + base64.b64encode((HERE / "fonts" / n).read_bytes()).decode()  # noqa: E731
            self.page.evaluate("o => bookSetup(o)", {"hand": font("hand.woff2"), "marker": font("marker.woff2")})
            self.page.evaluate("f => bookOpen(f)", self.film)
            if self.errors:
                raise RuntimeError(f"the notebook does not open: {self.errors[0][:200]}")
        except Exception:
            self.__exit__()
            raise
        return self

    def swap(self, n: int, spec: dict) -> None:
        """Another drawing for scene n."""
        self.film["scenes"][n]["spec"] = spec
        self.page.evaluate("([n, s]) => bookSpec(n, s)", [n, spec])

    def part(self, n: int, first: int, last: int, dest: Path, fps: int = 30, enc: list[str] | None = None) -> None:
        """The pictures first..last-1 of the film as a silent clip; they belong to scene n (-1 = before the first scene,
        the number of scenes = after the last one)."""
        self.errors.clear()
        for i in self._call(f"bookPrepare({n})", 30):
            self._call(f"bookSheet({i})", 30)  # (a call of its own: behind an "await" no time limit stops code that never ends)
        ff = subprocess.Popen(
            ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg",
             "-framerate", str(fps), "-i", "-", "-vf", "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
             *(enc or ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p"]), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-color_range", "tv", "-frames:v", str(last - first), str(dest)], stdin=subprocess.PIPE)
        try:
            for f in range(first, last):
                ff.stdin.write(base64.b64decode(self._call(f"bookShot({f / fps!r})", 10)))
                if self.errors:
                    break
        except BrokenPipeError as e:
            raise RuntimeError("ffmpeg stopped while the page was being drawn") from e
        finally:
            try:
                ff.stdin.close()
            except OSError:
                pass
            if ff.wait(timeout=300) != 0 and not self.errors:
                raise RuntimeError(f"ffmpeg could not encode {dest.name}")
        if self.errors:
            raise RuntimeError(f"the page did not draw cleanly: {self.errors[0][:200]}")

    def cover(self, words: str, n: int, dest: Path) -> None:
        """The picture people click on: the words, the drawing of scene n, the robot."""
        self.errors.clear()
        self._call(f"prepare(BK.scenes[{n}].spec)", 20)
        dest.write_bytes(base64.b64decode(self._call(f"bookCover({json.dumps({'words': words, 'scene': n})})", 20)))
        if self.errors:
            raise RuntimeError(f"the cover did not draw cleanly: {self.errors[0][:200]}")


# ================================================================ cartoon stories (toon.html)

TOON_PEOPLE = ("man", "woman", "boy", "girl", "old man", "old woman", "baby")
TOON_ANIMALS = ("dog cat cow buffalo goat sheep horse donkey lion tiger elephant rabbit mouse monkey fox wolf deer bear "
                "pig squirrel camel turtle frog crocodile").split()
TOON_BIRDS = "owl parrot crow sparrow pigeon hen duck eagle peacock bird".split()
TOON_KINDS = TOON_PEOPLE + tuple(TOON_ANIMALS) + tuple(TOON_BIRDS) + ("ghost", "robot")
TOON_ACTIONS = ("stand walk tiptoe run jump sit sew sleep wave give hug peek cry point think cheer look_down eat fly").split()
TOON_EMOTIONS = "neutral happy love sad cry surprised scared angry sleep".split()
TOON_PLACES = ("room kitchen classroom shop office hospital street market school village field forest river mountain "
               "park palace beach desert cave space sky").split()
TOON_TIMES = "day morning evening night".split()
TOON_PROPS = ("shoe shoes piggy lamp bed blanket thread bag heart tree palm pine bush flower grass rock table chair bench "
              "door book books ball kite phone laptop tv money coin coins gift box chest plate roti mango apple fruits cake "
              "sweets pot bucket cup bicycle car bus auto boat cart stall well hut house fire star key letter paper map "
              "umbrella clock crown sword torch magnifier bone fish balloon flag blackboard sign trophy medicine pillow "
              "mirror moon cloud rocket").split()
TOON_FX = "hearts rain snow sparkles leaves confetti".split()
TOON_SIGNS = "! ? idea heart music zzz anger sweat".split()
TOON_HAIR = "short pigtails ponytail long bun bald spiky".split()
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _num(v, lo: float, hi: float, default=None):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return default if v != v else max(lo, min(hi, v))


def clean_cast(raw) -> dict:
    """The characters of a cartoon story, checked: {id: {kind, colours ...}}; unknown kinds are dropped."""
    cast = {}
    items = raw.items() if isinstance(raw, dict) else ((c.get("id"), c) for c in raw or [] if isinstance(c, dict))
    for cid, c in items:
        if not isinstance(c, dict) or not cid:
            continue
        kind = str(c.get("kind") or "").strip().lower().replace("_", " ")
        if kind not in TOON_KINDS:
            continue
        ch = {"kind": kind}
        for k in ("skin", "hair", "top", "bottom", "shoes", "color"):
            if isinstance(c.get(k), str) and _HEX.match(c[k].strip()):
                ch[k] = c[k].strip()
        if c.get("hairStyle") in TOON_HAIR:
            ch["hairStyle"] = c["hairStyle"]
        for k in ("moustache", "glasses", "pants", "hat"):
            if c.get(k) is True:
                ch[k] = True
        size = _num(c.get("size"), 0.6, 1.5)
        if size:
            ch["size"] = size
        if kind in TOON_PEOPLE:
            ch.setdefault("skin", "#c58a5c")
            ch.setdefault("hairStyle", "short")
        cast[str(cid)[:12]] = ch
    return cast


def clean_scene(raw, cast: dict) -> dict | None:
    """One cartoon scene, checked against what the engine can draw; None when nothing usable is left."""
    if not isinstance(raw, dict):
        return None
    place = str(raw.get("place") or "").strip().lower()
    spec = {"place": place if place in TOON_PLACES else "room",
            "time": raw.get("time") if raw.get("time") in TOON_TIMES else "day", "actors": [], "props": []}
    for a in (raw.get("actors") or [])[:4]:
        if not isinstance(a, dict) or str(a.get("id")) not in cast:
            continue
        kind = cast[str(a["id"])]["kind"]
        act = {"id": str(a["id"]), "x": _num(a.get("x"), 0.08, 0.92, 0.5),
               "action": a.get("action") if a.get("action") in TOON_ACTIONS else "stand",
               "emotion": a.get("emotion") if a.get("emotion") in TOON_EMOTIONS else "neutral"}
        if _num(a.get("from"), -0.3, 1.3) is not None:
            act["from"] = _num(a.get("from"), -0.3, 1.3)
            end = _num(a.get("end"), 0.5, 8)
            if end:
                act["end"] = end
        if a.get("face") in (1, -1):
            act["face"] = a["face"]
        if a.get("then") in TOON_ACTIONS:
            act["then"] = a["then"]
            if a.get("thenEmotion") in TOON_EMOTIONS:
                act["thenEmotion"] = a["thenEmotion"]
            if "from" not in act:
                act["at"] = _num(a.get("at"), 0.3, 8, 1.5)
        if a.get("talk") is True:
            act["talk"] = True
        if a.get("bubble") in TOON_SIGNS:
            act["bubble"] = a["bubble"]
        elif isinstance(a.get("say"), str) and a["say"].strip():
            act["say"] = " ".join(a["say"].split()[:4])[:28]
        if "bubble" in act or "say" in act:
            act["sayAt"] = _num(a.get("sayAt"), 0, 6, 0.6)
        if a.get("hold") in TOON_PROPS and kind in TOON_PEOPLE + ("robot",):
            act["hold"] = a["hold"]
        if kind in TOON_BIRDS and act["action"] == "fly":
            act["y"] = 0
        act["scale"] = _num(a.get("scale"), 0.7, 1.6, 1.25 if kind in TOON_PEOPLE else 1.1)
        spec["actors"].append(act)
    for pr in (raw.get("props") or [])[:6]:
        if isinstance(pr, dict) and pr.get("type") in TOON_PROPS:
            item = {"type": pr["type"], "x": _num(pr.get("x"), 0.05, 0.95, 0.5), "scale": _num(pr.get("scale"), 0.5, 1.8, 1.0)}
            if pr.get("front") is True:
                item["front"], item["y"] = True, 30
            if isinstance(pr.get("color"), str) and _HEX.match(pr["color"]):
                item["color"] = pr["color"]
            if pr.get("open") is True:
                item["open"] = True
            if isinstance(pr.get("text"), str):
                item["text"] = pr["text"][:10]
            spec["props"].append(item)
    if raw.get("fx") in TOON_FX:
        spec["fx"] = raw["fx"]
    cu = raw.get("closeup")
    if isinstance(cu, dict) and cu.get("prop") in TOON_PROPS:
        spec["closeup"] = {"prop": cu["prop"], "at": _num(cu.get("at"), 0.2, 6, 1.0)}
    cam = raw.get("camera")
    if isinstance(cam, dict):
        spec["camera"] = {"from": _num(cam.get("from"), 1.0, 1.3, 1.0), "to": _num(cam.get("to"), 1.0, 1.35, 1.08),
                          "x": _num(cam.get("x"), 0.2, 0.8, 0.5), "y": 0.6}
    if spec["time"] == "night":
        spec["lights"] = [{"x": a["x"], "y": -320, "r": 520} for a in spec["actors"][:2]] or [{"x": 0.5, "y": -320, "r": 560}]
    return spec if spec["actors"] or spec["props"] or "closeup" in spec else None


class ToonStudio(Studio):
    """The cartoon-story page: `with ToonStudio(0, fonts_dir, devanagari) as s: s.clip(spec, cast, ...)`."""

    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        try:
            self.browser = _launch(self._pw)
            self.page = self.browser.new_page(viewport={"width": 1080, "height": 1920})
            self.errors: list[str] = []
            self.page.on("console", lambda m: self.errors.append(m.text) if "error" in m.text.lower() else None)
            self.page.on("pageerror", lambda e: self.errors.append(str(e)))
            self.page.goto((HERE / "toon.html").as_uri())
            self.page.evaluate("o => setup(o)", {"fonts": _font_urls(self.fonts_dir, self.devanagari),
                                                  "skin": os.getenv("TOON_SKIN", "")})
        except Exception:
            self._pw.stop()
            raise
        return self

    def still(self, spec: dict, cast: dict, u: float, d: float, dest: Path, t0: float = 0.0) -> None:
        dest.write_bytes(base64.b64decode(self.page.evaluate("([s,c,u,d,t]) => frame(s,c,u,d,t,0.95)", [spec, cast, u, d, t0])))

    def clip(self, spec: dict, cast: dict, seconds: float, dest: Path, t0: float = 0.0, fps: int = 30,
             enc: list[str] | None = None, fade_at: float = 0.0) -> None:
        """The scene as a silent clip of exactly round(seconds * fps) frames."""
        self.errors.clear()
        self.page.evaluate("([s,c]) => { window.SPEC = s; window.CAST = c; }", [spec, cast])
        frames = int(round(seconds * fps))
        ff = subprocess.Popen(
            ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg",
             "-framerate", str(fps), "-i", "-", *(enc or ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p"]),
             "-frames:v", str(frames), str(dest)], stdin=subprocess.PIPE)
        try:
            for f in range(frames):
                ff.stdin.write(base64.b64decode(self.page.evaluate(
                    "([u,d,t,fa]) => frame(window.SPEC,window.CAST,u,d,t,0.93,fa)", [f / fps, seconds, t0, fade_at])))
            ff.stdin.close()
        except BrokenPipeError as e:
            raise RuntimeError("ffmpeg stopped while the scene was being drawn") from e
        finally:
            if ff.wait(timeout=300) != 0:
                raise RuntimeError(f"ffmpeg could not encode {dest.name}")
        if self.errors:
            raise RuntimeError(f"the scene did not draw cleanly: {self.errors[0][:200]}")


def check_customs(job: dict) -> list[str]:
    """What is wrong with each custom scene of a job ("" = fine). Run as its own process (see __main__), so
    code that never returns can be stopped from outside."""
    found = []
    with Studio(job.get("seed", 0), job.get("fonts_dir", ""), bool(job.get("devanagari"))) as studio:
        for sc in job["scenes"]:
            try:
                found.append(studio.probe(sc["spec"], sc["seconds"], sc.get("t0", 0.0), job.get("top", 330)))
            except Exception as e:  # noqa: BLE001
                found.append(f"could not be drawn: {str(e)[:200]}")
    return found


if __name__ == "__main__":
    if sys.argv[1] == "check":  # render.py check job.json result.json
        Path(sys.argv[3]).write_text(json.dumps(check_customs(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))))
        sys.exit(0)
    specs, out = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with Studio(int(sys.argv[3]) if len(sys.argv) > 3 else 0) as studio:
        for n, raw in enumerate(specs):
            spec = clean_spec(raw)
            if not spec:
                print(f"scene {n}: unusable spec {raw!r}")
                continue
            for j, u in enumerate((1.0, 2.4, 3.6)):
                studio.still(spec, u, 4.0, out / f"s{n:02d}_{j}.jpg", t0=n * 4.0)
        print("errors:", studio.errors or "none")
