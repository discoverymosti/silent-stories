---
name: upload-check
description: Check the latest uploads of both YouTube channels (did it upload, length, who wrote it, pictures, checks, errors, Claude credit). Use when the owner asks "did it upload", "check the last video", "what went wrong" or wants an upload report.
---

# Upload check

1. From the repository root, bring in the newest upload logs, then run the check (read-only):

   ```bash
   git fetch -q origin main && git merge -q --no-edit origin/main
   ```

   ```bash
   python scripts/upload_check.py
   ```

   Add a number to see more runs per channel, for example `python scripts/upload_check.py 4`.

2. Read the output for each channel:
   - `uploaded ...` lines are the three newest uploads from the channel's log (`done.txt`).
   - Each run shows what was due, the title, the voice length, the picture checks, the opening and title
     checks, teasers, the upload link, and any error line.
   - `written by` counts which AI answered; `pictures` counts where each scene's picture came from
     (`fallback` or `reframe` means a picture could not be drawn).
   - A Short should have about 50-55 s of speech. A film day has no Shorts unless the film failed.

3. If a run failed or made no video when one was due, find the cause in that run's log lines before
   answering. Do not start, re-run or change anything unless the owner asks.

4. Answer the owner in plain English, result first: what uploaded and when (with links), anything that
   failed and why in one line each, and anything unusual (wrong length, missing pictures, the paid AI not
   used). Keep it short. Views can be read from the public `www.youtube.com` pages if the owner asks.
