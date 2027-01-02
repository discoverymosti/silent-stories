# Rules for working in this repository

This repository makes and uploads videos for two YouTube channels, fully automatically, with GitHub Actions.

| Channel | Language and audience | Files |
|---|---|---|
| DiscoveryMosti (Entertainment) | Hindi, viewers in India | repository root (`stories.txt`, `done.txt`, `host.json`) |
| Discovery Mosti TECH | English, viewers in the USA | `channels/tech/` |

## The owner's standing rules

- **Pull requests:** open one only when the owner asks. Merge only when the owner says "Merge the pull request", each time.
- **Branches:** push only to the session's own branch. Never force-push. Bring in main with `git fetch origin main && git merge --no-edit origin/main`.
- **Secrets:** API keys live only in GitHub secrets. Never print, paste or commit one. If a workflow log shows part of a secret, delete that run and tell the owner.
- **Privacy:** never send the owner's name, email or other personal details to an outside service.
- **People in videos:** invented people only. Never a real person's face, name or voice (the narration is the owner's own cloned voice).
- **Honest videos:** titles, tags and thumbnails promise only what the video shows. Facts in explainers are checked.
- **Tests:** say plainly what was tested and what was not. Sound cannot be checked by listening here; say so.
- **Writing to the owner:** short, plain English, the result first. The owner is not a programmer.

## How it runs

- `scripts/pipeline.py` makes one video per run: idea, screenplay, pictures, voice, music, edit, upload.
- `.github/workflows/publish.yml` (Entertainment) and `publish-tech.yml` (Tech) run it. `scripts/due.py` decides first whether a video is due, so starting a run is always safe.
- Publishing windows (in the audience's time): Shorts 11-15 and 18-22 every day; long videos 14-18 on Wednesday and Sunday (Entertainment) and Saturday (Tech).
- On a long-video day the long video is the only upload; the evening Short goes out only if it failed.
- Settings are GitHub repository variables read in the workflows (for example `SHORT_SECONDS`, `TEASERS`, `CHANNEL_HOST`, `HOOK_CHECK`, `TITLE_CHECK`, `FILM_DAY_SHORTS`, `MAIN_LOOK`, `CUSTOM_SCENES`). Each has a working default in the code; add an off switch for every new feature the same way.
- Variables and secrets cannot be changed from a session: give the owner the exact name and value to set.

## The look and the formats

- Entertainment, every video: a living Madhubani painting (`VISUAL_STYLE=madhubani`), about one minute per Short. The AI paints only the figures on plain coloured paper; `scripts/folk.py` (code, no AI) paints the ground with moving flowers, birds and fish (`FOLK_PAINT`), opens a Short as an ink drawing that fills with colour (`FOLK_OPENING`) and paints a frame around the video as the story goes on (`FOLK_FRAME`). 0 = off for each. A failed step is made the plain way.
- The parrot Rangi (`host.json`) sits on that frame, drawn by code, and speaks with the narrator (`RANGI_ON_FRAME`; 0 = drawn into the pictures by the AI).
- Image models draw the words they are told to avoid: prompts name only what should be there.
- Look test: off since 2 Jan 2027, when the owner chose Madhubani for everything. `STYLE_TEST=poster` would start it again (one of the day's two Shorts in the other look, swapping slots daily; `style_test.txt` lists which video had which look).
- Entertainment Short formats: idiom story, "what would you do?" dilemma, unsung Indian job. Tech: hidden feature, spec explained, AI explained, plus daily news.
- After a narrated film, 2-3 teaser Shorts are cut from the film itself.
- Bit, a small robot drawn by code, is in the corner of every Tech Short (`TECH_HOST`, 0 = off; hashtag `#BitExplains`).
- Tech Shorts are animated diagrams drawn by code (`scripts/diagram`) in the channel's own notebook look: cream graph paper, ink and marker colours, hand-drawn wobble, handwritten labels (`TECH_LOOK`, `neon` = the earlier dark look; `TECH_LETTERS`, `plain` = a computer font). In each one Claude writes fresh animation code for up to 3 scenes (`CUSTOM_SCENES`, 0 = off); code that fails its trial keeps the ready-made diagram.
- The Tech deep dive (Saturday) is an open notebook drawn by code from the first picture to the last (`scripts/diagram/book.js`): the scene's diagram on the left page, its note written by hand on the right one, a page for every chapter, Bit reading along, its own cover. It needs no picture service, so the free pictures stay for the Sunday film (`TECH_FILM_LOOK`, `pictures` = AI pictures, which are also used when the notebook can't be drawn). A browser that crashes or hangs while it draws is replaced by a fresh one, at most three times. No number stands on a page that the voice does not say.
- The words on covers, the closing line and a film's title stand on painted boards that hide no face, and close shots keep faces whole (`scripts/faces.py`, a small free face finder that runs here). Words on Hindi covers are Hindi (`COVER_LANGUAGE`); Hindi letters are drawn larger (`HINDI_TEXT_SCALE`).
- A Short's own cover is set by a step after the upload (`scripts/cover.py`, `SHORTS_COVER`, 0 = off), because YouTube takes it only after it has processed the video.

## Writers and pictures

- Text: Claude while the paid period lasts (`PAID_UNTIL`, `PAID_BUDGET_USD`, `PAID_CREDIT_USD`; spending is logged in `spend.txt`), then the AIReiter Coding Plan, then Gemini and free services. Nothing is ever charged beyond the credit.
- Pictures: free services only, mainly Cloudflare (10,000 neurons a day, shared by all runs). Every picture is checked (limbs, duplicates, garbled writing) and redrawn if broken. Cloudflare counts the last 24-25 hours, not the calendar day; an Entertainment Short waits up to 75 minutes for it (`CF_WAIT_MIN`).
- Voice: a line far too long, short, high or low for its words is spoken again (`VOICE_LENGTH_CHECK`, `VOICE_PITCH_TAKES`); lines already spoken are kept for the next try (`KEEP_VOICE`).

## Checking work

- `check-ai.yml` (run by hand) tests every AI key and shows the paid tier.
- `style-samples.yml` draws sample pictures when a request file under `style-samples/` is pushed (`host-request.txt` draws the channel character).
- New pipeline steps are "best effort": a failed check or rewrite keeps the first draft and never stops a video.
- Test a change with stand-in data before pushing, then read the first real run's log.
- `check.yml` runs `scripts/selfcheck.py` on every push to a work branch (scripts load, workflows valid, no name twice in a step, every setting reaches the "Make the Short" step, an upload is recorded even when the first save is refused, the drawing and painting code work). A red cross on the pull request means do not merge.
- Timing: the exact timers are scheduled tasks that must run in a session with access to this repository (on 30 Dec 2026 two were moved to sessions without it and failed for three days). `clock.yml` is the backup on GitHub: one schedule line per hour, because GitHub starts each line only about once a day and about 5 hours late (`UPLOAD_CLOCK`, 0 = off).
- The step "Update story queue" stays directly after "Make the Short" with `always()`: an upload that is not recorded in `done.txt` is made and uploaded again. If it still could not be saved, `due.py` reads it back from the run's log (`SAVE_CHECK`, 0 = off).
- Queue files are merged line by line (`.gitattributes`, `scripts/merge_queue.py`). A preview on a work branch saves only its spending; before a merge take main's own queues, pace and lessons (`git checkout origin/main -- <file>`) if the branch changed them, so that no used idea comes back.
- An idea that failed three times lets the next one go first (`STORY_TRIES`, 0 = off).
- A failed video's screenplay is kept in `bank/retry/` and used once by the next try.
- `retry.yml` starts a failed automatic upload again after 30 minutes, at most twice (`AUTO_RETRY`, 0 = off).
- The voice model is pinned to one version (`VOICE_MODEL_REV`, `main` = newest).
- A new setting goes in the `env:` of the step "Make the Short", not only "Is a video due?".

## GitHub access from a session

- Use `gh api` (REST) only. Use `www.youtube.com`, not `youtube.com`.
- Run artifacts cannot be downloaded; read the run logs instead.
