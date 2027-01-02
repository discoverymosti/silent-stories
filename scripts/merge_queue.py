"""Git merge driver for the idea queues (stories.txt, films.txt), used by the step "Update story queue" when the
queue was also edited on github.com during the run: that queue is kept, without the ideas this run used and with
the ideas it added. git calls it with three files: before both changes, github.com's version, this run's version."""
import sys
from pathlib import Path


def merge(before: list[str], theirs: list[str], ours: list[str]) -> list[str]:
    used = set(before) - set(ours)
    return [x for x in theirs if x not in used] + [x for x in ours if x not in before and x not in theirs]


if __name__ == "__main__":
    texts = [Path(p).read_text(encoding="utf-8").splitlines() for p in sys.argv[1:4]]
    Path(sys.argv[2]).write_text("\n".join(merge(*texts)).rstrip() + "\n", encoding="utf-8")
