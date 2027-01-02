"""
Is a video due right now? Runs first in every automatic run, in seconds, before anything heavy.

GitHub starts scheduled workflows late, or drops them, when it is busy, so the workflow is
started several times per publishing window (and optionally by an external timer). The first
run that gets through makes the video; the others see it in done.txt and stop. Result: one video
per window, never zero because GitHub skipped a slot, never two.

Manual runs (Run workflow) always go ahead with the format chosen in the form, unless "only_if_due"
(timer mode) is ticked: then they are judged like a timer tick, so an external timer can never double up.
Writes go=true|false and format=short|film to $GITHUB_OUTPUT.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CHANNEL = (os.getenv("CHANNEL") or "main").strip().lower()
CH_DIR = ROOT if CHANNEL == "main" else ROOT / "channels" / CHANNEL
DONE = CH_DIR / "done.txt"

# Publishing windows in the AUDIENCE's local time: (start hour, end hour, weekdays with Monday = 0).
# Each window opens about an hour before that audience is most online, so the video is already up
# when they start scrolling. Daylight saving is handled by the time zone, not by hand.
#
# Main (entertainment, Hindi) channel: viewers in India.
#   Shorts every day: 11:00-15:00 (up before the lunch break, 12-2 pm) and 18:00-22:00 (up before
#   the evening peak, 7-10 pm). Films (about 8-9 minutes, what the channel's subscribers came for):
#   Wednesday and Sunday 14:00-18:00, up before the evening.
TZ = ZoneInfo("Asia/Kolkata")
WINDOWS = {
    "film": [(14, 18, {2, 6})],
    "short": [(11, 15, set(range(7))), (18, 22, set(range(7)))],
}
if CHANNEL == "tech":  # Discovery Mosti TECH (English): viewers in the USA, Eastern time
    # Shorts every day: 11:00-15:00 ET (lunch on the East coast, morning on the West coast) and
    # 18:00-22:00 ET (evening in the East, after work in the West). Weekly deep dive (long video):
    # Saturday 14:00-18:00 ET, between the two Shorts, when people have time for a longer watch.
    TZ = ZoneInfo("America/New_York")
    WINDOWS = {"film": [(14, 18, {5})], "short": [(11, 15, set(range(7))), (18, 22, set(range(7)))]}


# SHORTS_PER_DAY=2 (what the workflows set): a lunchtime and an evening Short every day, also on the
# channel's film day. SHORTS_PER_DAY=1 keeps only the evening Short, and none on the film day (for when
# the free picture services have to be spared: they cover about two picture videos a day in all).
SHORTS_PER_DAY = int(os.getenv("SHORTS_PER_DAY") or 1)
if SHORTS_PER_DAY < 2:
    film_days = set().union(*(days for _, _, days in WINDOWS["film"]))
    WINDOWS["short"] = [(start, end, days - film_days) for start, end, days in WINDOWS["short"][-1:]]

# FILM_DAY_SHORTS=0 (the default): on the channel's film day the film is the day's only upload. The
# lunchtime Short is left out, and the evening Short only goes out if no film got uploaded that day
# (a backup, so the channel never has an empty film day). FILM_DAY_SHORTS=1 keeps the Shorts too.
FILM_DAY_SHORTS = (os.getenv("FILM_DAY_SHORTS") or "0").strip() == "1"
FILM_DAYS = set().union(*(days for _, _, days in WINDOWS["film"]))
FILM_END = max(end for _, end, _ in WINDOWS["film"])


def film_day_blocks_short(local: datetime) -> bool:
    """True when a Short must wait for, or give way to, the film on a film day."""
    if FILM_DAY_SHORTS or local.weekday() not in FILM_DAYS:
        return False
    if local.hour < FILM_END:
        return True  # the film is still to come today
    last = last_upload("film")
    return bool(last and last.astimezone(TZ).date() == local.date())


def last_upload(fmt: str) -> datetime | None:
    """Time of the newest upload of this format in done.txt (lines: idea | url | time | format)."""
    if not DONE.exists():
        return None
    for line in reversed(DONE.read_text(encoding="utf-8").splitlines()):
        parts = [x.strip() for x in line.split(" | ")]
        if len(parts) < 4 or parts[-1] != fmt or not parts[-3].startswith("http"):
            continue
        try:
            return datetime.strptime(parts[-2], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def _cron_values(field: str, lo: int, hi: int) -> set[int]:
    out: set[int] = set()
    for part in field.split(","):
        if part == "*":
            out |= set(range(lo, hi + 1))
        elif "-" in part:
            a, b = part.split("-")
            out |= set(range(int(a), int(b) + 1))
        else:
            out.add(int(part))
    return out


def planned_time(cron: str, now: datetime) -> datetime | None:
    """When a scheduled run was meant to start. GitHub has been starting scheduled runs 4-5+ hours
    late (Oct 2026), so a late try must count for the window it was planned for, not the one it
    lands in. Supports the 'M H * * DOW' crons used in publish.yml."""
    try:
        minute, hours, _, _, dows = cron.split()
        hour_set, dow_set = _cron_values(hours, 0, 23), _cron_values(dows, 0, 6)
        t = now.replace(minute=int(minute), second=0, microsecond=0)
    except (ValueError, AttributeError):
        return None
    for back in range(0, 30):  # the latest matching time in the last 30 hours
        c = t - timedelta(hours=back)
        if c <= now and c.hour in hour_set and (c.weekday() + 1) % 7 in dow_set:
            return c
    return None


def decide(now: datetime, event: str, manual_format: str, schedule: str = "",
           only_if_due: bool = False) -> tuple[bool, str, str]:
    if event not in ("schedule", "repository_dispatch") and not only_if_due:
        return True, manual_format or "short", "manual run"
    current = due_at(now, now)
    planned = planned_time(schedule, now) if event == "schedule" else None
    if planned is None or now - planned <= timedelta(minutes=30):
        return current
    # a run that GitHub started hours late: a long video it was planned for still comes first; then the
    # window that is open NOW (January 2027: late runs counted as the lunchtime Short, went up in the
    # evening and so filled the evening's place too: one Short a day instead of two); then its own window
    late = due_at(planned, now)
    if late[0] and late[1] == "film":
        return late
    return current if current[0] else late


def due_at(when: datetime, now: datetime) -> tuple[bool, str, str]:
    """Is a video due in the window that is open at `when`?"""
    late = f", started {(now - when).total_seconds() / 3600:.1f} h late" if now - when > timedelta(minutes=30) else ""
    local = when.astimezone(TZ)  # the windows are in the audience's own time
    for fmt in ("film", "short"):  # where a film and a Short window overlap, the film goes first
        for start, end, days in WINDOWS[fmt]:
            if local.weekday() not in days or not start <= local.hour < end:
                continue
            opened = local.replace(hour=start, minute=0, second=0, microsecond=0)
            last = last_upload(fmt)
            if last and last >= opened:
                continue  # this window's video is already up; another format may still be due
            if fmt == "short" and film_day_blocks_short(local):
                return False, "short", f"film day: no Short, the film is the day's upload{late}"
            return True, fmt, f"{fmt} due ({start:02d}:00-{end:02d}:00 {TZ.key} window{late})"
    return False, "short", f"nothing due (outside a window, or this window's video is already up{late})"


def main() -> None:
    if not (CH_DIR / "yt_token.enc").exists() and not os.getenv("YT_REFRESH_TOKEN"):
        go, fmt, why = False, "short", f"the {CHANNEL} YouTube channel is not connected yet (Connect YouTube channel)"
    else:
        go, fmt, why = decide(datetime.now(timezone.utc), os.getenv("EVENT", ""), os.getenv("MANUAL_FORMAT", ""),
                              os.getenv("SCHEDULE", ""), os.getenv("ONLY_IF_DUE", "").lower() == "true")
    print(f"{'GO' if go else 'SKIP'}: {why}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"go={'true' if go else 'false'}\nformat={fmt}\n")
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"**{'Making a ' + fmt if go else 'Nothing to do'}**: {why}\n")


if __name__ == "__main__":
    main()
