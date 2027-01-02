"""What happened to the latest uploads: for each channel, the newest lines of its upload log and a
summary of its newest runs' logs (who wrote it, pictures, voice length, checks, errors).
Read-only. Needs the `gh` CLI (REST). Usage: python scripts/upload_check.py [runs per channel, default 2]"""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "discoverymosti/silent-stories"
CHANNELS = {"Entertainment": ("publish.yml", ROOT / "done.txt"), "Tech": ("publish-tech.yml", ROOT / "channels/tech/done.txt")}
KEEP = re.compile(r"^(GO|SKIP):|^(Instagram|Facebook)[ \w]*: |AI tier:|^\[\w[\w-]*\] |^Title:|look test:|  voice: |frame check:|pose check:|second poses:|"
                  r"opening check:|finished file:|written by:|CLAUDE OFF|channel character:|custom animation: \d|notebook: |diagrams: |title check:|keywords:|picture check:|Rendered |Uploaded as|Teasers:|  teaser \d|"
                  r"not made|is not made|Traceback|##\[error\]|budget|used up|pictures looked at")


def gh(path: str) -> str:
    return subprocess.run(["gh", "api", path], capture_output=True, text=True, check=True).stdout


def age(stamp: str) -> str:
    try:
        t = datetime.strptime(stamp.replace("Z", "+0000"), "%Y-%m-%dT%H:%M%z" if len(stamp) < 18 else "%Y-%m-%dT%H:%M:%S%z")
    except ValueError:
        return stamp
    h = (datetime.now(timezone.utc) - t).total_seconds() / 3600
    return f"{stamp} ({h:.0f} h ago)" if h < 72 else f"{stamp} ({h / 24:.0f} days ago)"


def run_summary(run: dict) -> list[str]:
    out = [f"  run {run['id']} | {age(run['created_at'])} | {run['event']} | {run['conclusion'] or run['status']}"]
    try:
        job = json.loads(gh(f"repos/{REPO}/actions/runs/{run['id']}/jobs"))["jobs"][0]["id"]
        log = [re.sub(r"^\S+Z ", "", x) for x in gh(f"repos/{REPO}/actions/jobs/{job}/logs").splitlines()]
    except (subprocess.CalledProcessError, KeyError, IndexError, ValueError) as e:
        return out + [f"    (log not readable: {str(e)[:80]})"]
    writers, sources, speech = {}, {}, 0.0
    for line in log:
        if m := re.match(r"\s+answer by (.+)", line):
            writers[m.group(1).strip()] = writers.get(m.group(1).strip(), 0) + 1
        elif m := re.match(r"\s+scene +\d+ \[([^\]]+)\]", line):
            sources[m.group(1).strip()] = sources.get(m.group(1).strip(), 0) + 1
        elif m := re.search(r"line_\d+\.wav \[\w+\]: ([\d.]+) s of speech", line):
            speech += float(m.group(1))
        elif KEEP.search(line) and "[36;1m" not in line and not line.startswith(("[notice]", "[command]")):
            out.append("    " + " ".join(line.split())[:230])
    if writers:
        out.append("    written by: " + ", ".join(f"{k} x{v}" for k, v in sorted(writers.items(), key=lambda x: -x[1])))
    if sources:
        out.append("    pictures: " + ", ".join(f"{k} x{v}" for k, v in sorted(sources.items(), key=lambda x: -x[1])))
    if speech:
        out.append(f"    speech in the voice lines: {speech:.0f} s")
    return out


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2
    for name, (workflow, done) in CHANNELS.items():
        print(f"== {name}")
        lines = [x for x in done.read_text(encoding="utf-8").splitlines() if " | http" in x][-3:] if done.exists() else []
        for x in lines:
            parts = [p.strip() for p in x.split(" | ")]
            print(f"  uploaded {age(parts[-2])} | {parts[-1]} | {parts[-3]} | {parts[0][:90]}")
        runs = json.loads(gh(f"repos/{REPO}/actions/workflows/{workflow}/runs?per_page=12"))["workflow_runs"]
        shown = 0
        for run in runs:  # runs that made nothing ("SKIP") are listed in one line
            summary = run_summary(run)
            if any(x.strip().startswith("SKIP:") for x in summary) and run["conclusion"] == "success":
                print(summary[0] + " | nothing was due")
                continue
            print("\n".join(summary))
            shown += 1
            if shown >= n:
                break
    logs = [f for f in [ROOT / "spend.txt", *sorted((ROOT / "bank").glob("spend-*.txt"))] if f.exists()]
    if logs:  # the uploads' log plus the logs of screenplays written ahead
        rows = sorted(x.split("|") for f in logs for x in f.read_text(encoding="utf-8").splitlines()
                      if x.count("|") == 2 and not x.startswith("#"))
        month = datetime.now(timezone.utc).strftime("%Y-%m")
        total = sum(float(r[2]) for r in rows if "claude" in r[1])
        print(f"== Paid AI\n  Claude logged in total: ${total:.2f}; this month: "
              f"${sum(float(r[2]) for r in rows if r[0].strip().startswith(month)):.2f}; last entry: "
              f"{rows[-1][0].strip() if rows else 'none'}")


if __name__ == "__main__":
    main()
