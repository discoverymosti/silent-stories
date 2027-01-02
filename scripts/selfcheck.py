#!/usr/bin/env python3
"""Safety check run on every push (.github/workflows/check.yml): quick tests that catch mistakes which have
reached the channels before. It makes no video, calls no AI and needs no secret. Exit code 1 = do not merge.

1. every script compiles, and the main pipeline loads for both channels;
2. every workflow file is valid YAML;
3. every setting (repository variable) the video maker reads is passed to the step that makes the video,
   not only to another step (December 2026: the Tech look was set on the wrong step, so it never arrived);
4. the code of the drawing engine is valid JavaScript, and it really draws: one Short's diagram, some pages and the
   cover of a small notebook film (only where the playwright package and a Chrome are installed, as on GitHub);
5. the painting code (scripts/folk.py) finds the plain paper of a picture and paints on it.
4 and 5 also print how long a whole film would take on this computer, so a change that makes it slow is seen here first.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MAKER = "Make the Short"                                   # the step that runs scripts/pipeline.py
READERS = ["scripts/pipeline.py", "scripts/clone_voice.py", "scripts/diagram/render.py", "scripts/folk.py"]  # what that step runs
PUBLISH = ["publish.yml", "publish-tech.yml"]
problems: list[str] = []


def check(ok: bool, what: str) -> None:
    print(("  ok   " if ok else "  FAIL ") + what)
    if not ok:
        problems.append(what)


def read_names() -> set[str]:
    """Every environment name the video maker reads."""
    names: set[str] = set()
    for f in READERS:
        text = (ROOT / f).read_text(encoding="utf-8")
        names |= set(re.findall(r"""(?:os\.(?:getenv|environ\.get)|\b_on)\(\s*["']([A-Z][A-Z0-9_]+)["']""", text))
        names |= set(re.findall(r"""os\.environ\[\s*["']([A-Z][A-Z0-9_]+)["']\s*\]""", text))
    return names


def settings_reach_maker(workflow: dict, name: str, reads: set[str]) -> None:
    for job in workflow.get("jobs", {}).values():
        steps = job.get("steps") or []
        maker = next((s for s in steps if s.get("name") == MAKER), None)
        check(maker is not None, f"{name}: has a step called '{MAKER}'")
        if maker is None:
            continue
        have = set(maker.get("env") or {}) | set(job.get("env") or {}) | set(workflow.get("env") or {})
        for s in steps:
            if s is maker:
                continue
            for key, value in (s.get("env") or {}).items():
                if "vars." in str(value) and key in reads and key not in have:
                    check(False, f"{name}: setting {key} is on the step '{s.get('name')}' but not on '{MAKER}', "
                                 "so the video maker never receives it")
        check(True, f"{name}: {len(have & reads)} settings reach '{MAKER}'")


def upload_is_recorded(step: dict, tech: bool) -> bool:
    """Runs the step "Update story queue" for real, in small throw-away repositories: somebody else changed the same
    line meanwhile and GitHub refuses the first push. The new line of done.txt must arrive all the same."""
    ch = "channels/tech/" if tech else ""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "bin").mkdir()
        (t / "bin/sleep").write_text("#!/bin/sh\n")  # no waiting between the tries
        (t / "step.sh").write_text(step["run"], encoding="utf-8")
        env = {**os.environ, "PATH": f"{t}/bin:{os.environ['PATH']}", "HOME": tmp, "GIT_CONFIG_GLOBAL": os.devnull,
               "GIT_CONFIG_SYSTEM": os.devnull, "SIDE": "theirs"}
        r = subprocess.run(["bash", "-ec", f"""
            chmod +x bin/sleep; git init -q -b main src; cd src; git config user.name t; git config user.email t@t
            mkdir -p {ch or './'}voice; for f in {ch}stories.txt {ch}films.txt {ch}done.txt {ch}voice/pace.txt spend.txt; do echo 1 > $f; done
            cp '{ROOT}/.gitattributes' . 2>/dev/null || true; git add -A; git commit -qm a; cd ..
            git clone -q --bare src main.git; git clone -q main.git run; git clone -q main.git other
            cd other; git config user.name o; git config user.email o@o; echo 2 > {ch}voice/pace.txt; git commit -qam b; git push -q; cd ..
            printf '#!/bin/sh\\n[ -f seen ] || {{ touch seen; exit 1; }}\\n' > main.git/hooks/pre-receive; chmod +x main.git/hooks/pre-receive
            cd run; echo 'NEW UPLOAD' >> {ch}done.txt; echo 3 > {ch}voice/pace.txt; bash -e ../step.sh || true
            git -C ../main.git show main:{ch}done.txt"""], cwd=t, env=env, capture_output=True, text=True, timeout=120)
        return "NEW UPLOAD" in r.stdout


class OnceOnly(yaml.SafeLoader):
    """GitHub refuses a workflow file that gives a name twice, for example the same setting in one "env:" (2 Jan 2027:
    the Tech uploads would have stopped). The YAML reader alone takes the second one without a word."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            if key.value in seen:
                raise yaml.YAMLError(f"{key.value!r} is there twice (line {key.start_mark.line + 1}): GitHub refuses the file")
            seen.add(key.value)
        return super().construct_mapping(node, deep)


def main() -> int:
    print("1. scripts")
    for f in sorted((ROOT / "scripts").rglob("*.py")):
        try:
            compile(f.read_text(encoding="utf-8"), str(f), "exec")
            ok = True
        except SyntaxError as e:
            ok = False
            print(f"       {f.name} line {e.lineno}: {e.msg}")
        if not ok:
            check(False, f"{f.relative_to(ROOT)} compiles")
    check(not problems, "every script compiles")
    fonts = [ROOT / f"scripts/fonts/NotoSansDevanagari-{x}.ttf" for x in ("Regular", "Bold")]
    check(all(f.is_file() and f.stat().st_size > 99_000 for f in fonts), "the Hindi font is in place")
    for env in ({}, {"TECH": "1", "CHANNEL": "tech", "DIAGRAMS": "1"}, {"VIDEO_FORMAT": "film"}):
        r = subprocess.run([sys.executable, "-c", "import sys; sys.argv=['pipeline.py']; import pipeline"],
                           cwd=ROOT / "scripts", env={**os.environ, **env}, capture_output=True, text=True, timeout=120)
        check(r.returncode == 0, f"the pipeline loads ({' '.join(f'{k}={v}' for k, v in env.items()) or 'main channel'})")
        if r.returncode:
            print("       " + r.stderr.strip()[-400:].replace("\n", "\n       "))

    print("2. workflows")
    flows: dict[str, dict] = {}
    for f in sorted((ROOT / ".github/workflows").glob("*.yml")):
        try:
            flows[f.name] = yaml.load(f.read_text(encoding="utf-8"), OnceOnly)
            ok = isinstance(flows[f.name], dict) and "jobs" in flows[f.name]
        except yaml.YAMLError as e:
            ok = False
            print(f"       {str(e)[:300]}")
        if not ok:
            check(False, f"{f.name} is a valid workflow file")
    check(all(isinstance(v, dict) for v in flows.values()), f"{len(flows)} workflow files are valid")

    print("3. settings reach the video maker")
    reads = read_names()
    for name in PUBLISH:
        if isinstance(flows.get(name), dict):
            settings_reach_maker(flows[name], name, reads)
            steps = [s for j in flows[name]["jobs"].values() for s in j.get("steps") or []]
            names = [s.get("name") for s in steps]
            save = next((s for s in steps if s.get("name") == "Update story queue"), {})
            check("always()" in str(save.get("if")) and MAKER in names
                  and names.index("Update story queue") == names.index(MAKER) + 1,
                  f"{name}: the upload is recorded right after the video, also when a step fails")
            check(bool(save.get("run")) and upload_is_recorded(save, "tech" in name),
                  f"{name}: the upload is recorded although the first push is refused and a line was changed meanwhile")
        else:
            check(False, f"{name} exists")

    print("4. drawing engine")
    node = shutil.which("node")
    script = lambda f: "\n".join(re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", f.read_text(encoding="utf-8"), re.S))  # noqa: E731
    folder = ROOT / "scripts/diagram"
    for f in sorted(folder.glob("*.html")) + [folder / "book.js"]:
        # the open notebook is loaded into the page of engine.html: a name used twice would stop both
        code = script(f) if f.suffix == ".html" else script(folder / "engine.html") + "\n" + f.read_text(encoding="utf-8")
        if not node:
            print(f"  skip {f.name} (node is not installed here)")
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
            tmp.write(code)
        r = subprocess.run([node, "--check", tmp.name], capture_output=True, text=True, timeout=60)
        os.unlink(tmp.name)
        check(r.returncode == 0, f"{f.name} is valid JavaScript")
        if r.returncode:
            print("       " + r.stderr.strip()[:400].replace("\n", "\n       "))

    test = """
import base64, io, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, 'scripts/diagram')
try:
    import playwright
except ImportError:
    raise SystemExit('skip')
from PIL import Image
import render as dg
hero = dg.clean_spec({'type': 'hero', 'icon': 'satellite', 'label': 'flat dish', 'effect': 'pulse', 'mark': 'check'})
flow = dg.clean_spec({'type': 'flow', 'nodes': [{'icon': 'satellite', 'label': 'sky'}, {'icon': 'wifi', 'label': 'dish'}, {'icon': 'house', 'label': 'home'}]})
def colours(jpg):
    return len(Image.open(io.BytesIO(jpg)).convert('RGB').resize((96, 54)).getcolors(6000) or [0] * 6001)
with tempfile.TemporaryDirectory() as tmp:
    with dg.Studio(1, look='notebook') as s:
        s.still(flow, 3.0, 6.0, Path(tmp) / 'a.jpg')
        assert colours((Path(tmp) / 'a.jpg').read_bytes()) > 40, 'the diagram is empty'
film = {'title': 'A Test', 'kicker': 'Notebook', 'channel': 'Test', 'ending': 'One line to keep.', 'outro': 'Every week', 'start': 2.0, 'end': 14.0, 'total': 19.0,
        'pages': [{'heading': 'First', 'scenes': [0]}, {'heading': 'Second', 'scenes': [1]}],
        'scenes': [{'spec': hero, 'at': 2.0, 'sec': 6.0, 'note': 'Old way: 22,000 miles up', 'icon': 'satellite'},
                   {'spec': flow, 'at': 8.0, 'sec': 6.0, 'note': 'Three steps to your home', 'icon': 'house'}]}
with dg.BookStudio(film, 1) as b:
    spent = []
    for n, times in ((-1, (0.5, 1.6)), (0, (2.4, 5.0, 7.0)), (1, (8.1, 11.0, 13.0)), (2, (14.6, 18.0))):
        for i in b._call(f'bookPrepare({n},30)', 30):
            b._call(f'bookSheet({i})', 30)
        b._call('bookUnder()', 30)
        for t in times:
            began = time.time()
            shot = base64.b64decode(b._call(f'bookShot({t})'))
            spent.append(time.time() - began)
            assert colours(shot) > 40, f'the page at {t} s is empty'
    b.cover('TWO WORDS', 0, Path(tempfile.gettempdir()) / 'selfcheck-cover.jpg')
    assert not b.errors, b.errors[0]
print(f'drawn {sorted(spent)[len(spent) // 2] * 1000:.0f}')
"""
    r = subprocess.run([sys.executable, "-c", test], cwd=ROOT, capture_output=True, text=True, timeout=180)
    drawn = re.search(r"drawn (\d+)", r.stdout)
    if "skip" in r.stderr and not drawn:
        print("  skip the drawing itself (playwright is not installed here)")
    else:
        check(bool(drawn), "the drawing code draws a diagram, the notebook and its cover")
        if drawn:
            print(f"       {drawn[1]} ms a picture: a 3 minute deep dive takes about {5000 * int(drawn[1]) / 60000:.0f} min to draw here")
        else:
            print("       " + r.stderr.strip()[-400:].replace("\n", "\n       "))

    print("5. living painting")
    test = """
import sys
sys.path.insert(0, 'scripts')
from PIL import Image, ImageDraw
import folk
im = Image.new('RGB', (384, 672), (244, 200, 90)); d = ImageDraw.Draw(im)
d.rectangle([120, 260, 264, 640], fill=(190, 40, 40), outline=(10, 10, 10), width=5)
d.ellipse([130, 130, 254, 270], fill=(150, 95, 60), outline=(10, 10, 10), width=5)
p = folk.Painting(im, 'night', 3)
assert p.plain and len(p.motifs) > 5, (p.plain, len(p.motifs))
done = p.still()
assert done.size == (576, 1008) and done.getpixel((20, 500))[2] > 90, (done.size, done.getpixel((20, 500)))
busy = Image.effect_noise((8, 14), 120).resize((384, 672), Image.Resampling.NEAREST).convert('RGB')
assert not folk.Painting(busy, 'night', 3).plain
assert folk.border(540, 960).getpixel((270, 480))[3] == 0 and folk.parrot(0.6).getbbox()
p = folk.Painting(Image.open('style-samples/look-plain-2.jpg'), 'sun', 3)
found = sorted(p.faces)  # a man and a woman
assert len(found) == 2 and found[0][1] < 0.25 < 0.3 < found[1][1], found
for n, move in enumerate(('zoom_in', 'pan_right', 'pan_left')):  # no closer shot cuts a face in two
    crop = p.whole_faces(move, p.focus(n))
    for a, b, c, d in found:
        for k in (0, 1):
            x, y, z = folk._camera(move, k, crop)
            part = (min(x + 0.5 / z, c) - max(x - 0.5 / z, a)) / (c - a)
            assert part < 0.1 or part > 0.9, (move, k, part)
print('painted')
"""
    r = subprocess.run([sys.executable, "-c", test], cwd=ROOT, capture_output=True, text=True, timeout=180)
    check("painted" in r.stdout, "the painting code paints and finds the faces")
    if "painted" not in r.stdout:
        print("       " + r.stderr.strip()[-400:].replace("\n", "\n       "))
    test = """
import sys, time
sys.path.insert(0, 'scripts')
from PIL import Image, ImageDraw
import folk
class Nowhere:  # instead of ffmpeg, which is not installed here
    def __init__(self, *a, **k): self.stdin = self
    def write(self, b): pass
    def close(self): pass
    def wait(self): return 0
folk.subprocess.Popen = Nowhere
im = Image.new('RGB', (1344, 768), (244, 200, 90)); d = ImageDraw.Draw(im)
for x in (250, 800):
    d.rectangle([x, 330, x + 260, 740], fill=(190, 40, 40), outline=(10, 10, 10), width=6)
    d.ellipse([x + 20, 110, x + 240, 340], fill=(150, 95, 60), outline=(10, 10, 10), width=6)
import tempfile, os
with tempfile.TemporaryDirectory() as tmp:
    im.save(os.path.join(tmp, 'a.png'))
    job = lambda s: {'dest': os.path.join(tmp, 'a.mp4'), 'w': 1920, 'h': 1080, 'fps': 30, 'enc': [], 'seed': 3,
                     'shots': [{'picture': os.path.join(tmp, 'a.png'), 'seconds': s, 'move': 'zoom_in', 'crop': None}]}
    a = time.time(); folk.scene_video(job(0.1)); b = time.time(); folk.scene_video(job(1.1)); c = time.time()
each = (c - b - (b - a)) / 30
print(f'speed {b - a - 3 * each:.2f} {each * 1000:.0f}')
"""
    r = subprocess.run([sys.executable, "-c", test], cwd=ROOT, capture_output=True, text=True, timeout=180, env={**os.environ, "OMP_NUM_THREADS": "1"})
    speed = re.search(r"speed (-?[\d.]+) (\d+)", r.stdout)
    if speed:
        side_by_side = max(1, min(4, os.cpu_count() or 1))
        minutes = (60 * float(speed[1]) + 465 * 30 * int(speed[2]) / 1000) / 60 / side_by_side
        print(f"       {speed[1]} s a picture + {speed[2]} ms a frame: an 8 minute film takes about {minutes:.0f} min to paint here, {side_by_side} scenes at a time")
    else:
        print("       speed not measured: " + r.stderr.strip()[-200:])

    print(f"\n{'PROBLEMS: ' + str(len(problems)) if problems else 'All checks passed.'}")
    for p in problems:
        print(f"- {p}")
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("**Safety check: " + (f"{len(problems)} problem(s). Do not merge.**\n\n" + "".join(f"- {p}\n" for p in problems)
                                          if problems else "all checks passed.**\n"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
