# Silent Stories 🎬

This repository makes and uploads the videos of two YouTube channels by itself, with GitHub Actions. Every video is **narrated in the owner's own voice** (cloned from one recording), with music and short texts on the picture. No real or photorealistic people are shown. (The name comes from the first months, when the videos had no voice.)

| Channel | Viewers | What goes out | Its files |
|---|---|---|---|
| **DiscoveryMosti** (Entertainment) | India, in Hindi | 2 Shorts a day; on Wednesday and Sunday a film of about 8 minutes and its teasers instead | `stories.txt`, `films.txt`, `done.txt` |
| **Discovery Mosti TECH** | USA, in English | 2 Shorts a day; on Saturday a deep dive of about 3 minutes instead | the same names in `channels/tech/` |

```
idea (stories.txt, films.txt) ─► screenplay, written and checked by AI
  ─► pictures: living Madhubani painting (Entertainment) · drawings made by code (Tech)
  ─► your cloned voice + music + edit ─► YouTube ─► Instagram and Facebook ─► cover of the Short
```

## One-time setup (≈25 min)
*Actions* below is the tab of that name on this repository's GitHub page; the programs listed there are *workflows*. *Secrets* (hidden) and *variables* are the repository's settings.

### 1. API keys → GitHub secrets
Repo → **Settings → Secrets and variables → Actions → New repository secret**. Without an optional key, its step is left out or another service does it. More free services: [Free AI backups](#free-ai-backups-optional-all-free-tiers-no-card).

| Secret | Get it from | Cost |
|---|---|---|
| `GEMINI_API_KEY` | aistudio.google.com → Get API key | free tier |
| `CF_ACCOUNT_ID` / `CF_API_TOKEN` *(nearly all pictures come from here)* | dash.cloudflare.com → **Workers AI** → *Use REST API*: copy the Account ID, click *Create a Workers AI API Token* | free daily allowance |
| `YT_CLIENT_ID` / `YT_CLIENT_SECRET` | step 2 | free |
| `ANTHROPIC_API_KEY` *(optional: Claude, only in the [paid tier](#paid-ai-later-switches-on-by-itself-once-the-channel-earns))* | console.anthropic.com → API Keys | about $0.60-1 per Short, $2 per film screenplay |
| `AIREITER_CODING_KEY` *(optional: writes ideas and screenplays when Claude is off)* | aireiter.com → Coding Plan | prepaid plan with a weekly and a monthly limit |
| `VIDU_API_KEY` *(optional: paid moving clips)* | aireiter.com → API key | prepaid credit, at most `VIDU_BUDGET_USD` a month |
| `I2V_API_KEY` *(optional: moving clips, used only with `I2V_ON=1`)* | magichour.ai | its free plan puts a watermark on the clips |
| `FREESOUND_API_KEY` *(optional: sound effects, used only with `SOUND_FX=1`)* | freesound.org → sign up → freesound.org/apiv2/apply | free: CC0 sounds, no credit needed |
| `PIXABAY_API_KEY` *(optional: stock clips, last resort, not used with the Madhubani painting)* | pixabay.com/api/docs (sign in, key is shown on the page) | free |
| `PEXELS_API_KEY` *(optional: the same, only for the `real` look)* | pexels.com/api | free |

### 2. Connect your YouTube channel
**First a Google Cloud project (once for both channels):** console.cloud.google.com → new project → **APIs & Services → Library**: enable **YouTube Data API v3** and **YouTube Analytics API** → **OAuth consent screen**: External, then **Publish app** (in *Testing*, Google ends the connection after 7 days) → **Credentials → Create credentials → OAuth client ID → Desktop app**. Its ID and its secret are the GitHub secrets `YT_CLIENT_ID` and `YT_CLIENT_SECRET`. (A *Web* client also needs `http://localhost` under *Authorized redirect URIs*.)

**No computer needed:** Actions → **Connect YouTube channel** → Run workflow (leave *code* empty). Open the sign-in link from the log, choose the account of the channel, go past Google's "unverified app" warning, tap Allow, and copy the `http://localhost/?code=...` address you land on (the page shows an error, that is normal). Run the workflow again within a few minutes with this address in *code*; a code works once. The log shows your channel name; the token is saved encrypted as `yt_token.enc`. An old secret `YT_REFRESH_TOKEN` would be used first: delete it. If the log warns that Google will end the connection in a few days, publish the app (see above) and connect again. Every upload run checks the connection first; if it has expired, the run stops before it uses any AI.

**Or on your computer (Entertainment channel only):**
```bash
git clone https://github.com/discoverymosti/silent-stories && cd silent-stories
pip install google-auth-oauthlib google-api-python-client
# save the JSON file of the Desktop client as scripts/client_secret.json, then:
python scripts/connect_youtube.py
```
The script prints your channel name and the three secrets to add: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

### 3. Preview
**Actions → Silent Stories - Publish Short → Run workflow** (keep *Preview only* ticked); for the other channel **Discovery Mosti TECH - Publish Short**. A Short takes 15-45 minutes, a film 1.5-2 hours or more. Then download `short-N` (Tech: `tech-short-N`) from the run's Artifacts; they are kept for 14 days. A preview uploads nothing, but it uses AI credit and pictures like a real video.

### 4. Go live
- Once the voice sample (see *Narration* below) and the YouTube connection are there, the automatic uploads run in every window; nothing has to be started. To upload one now, run the workflow with *Preview only* unticked: the video goes out as **public**.
- Want to review videos first? Repo → Settings → Secrets and variables → Actions → Variables → add `YT_PRIVACY` = `private`, then publish each one in YouTube Studio.
- If the log says *YouTube keeps this video private although public was asked*, your Google Cloud project still needs YouTube's API audit (see *Good to know*).

## Cross-posting: Instagram, Facebook Page, X
After each **public** YouTube upload the workflow also posts:
- **Instagram:** the Short as a Reel, with at most five hashtags. Long videos stay on YouTube and Facebook.
- **Facebook Page:** the Short as a Page Reel, a long video as a Page video (above 90 MB as a smaller 720p copy).
- **One teaser of each film** goes to both as a Reel (`SOCIAL_TEASERS`).
- **X** (Entertainment only): title, three hashtags and the YouTube link.

Nothing is cross-posted while the YouTube video is private (`YT_PRIVACY` = `private`, or YouTube locked it). Each platform is optional and a failure on one never stops the others. If Meta refuses because a permission is missing, the run's page says what to do. A video that was not shared can be shared later: **Actions → Share to Facebook & Instagram** uses the copies of the last 14 days (not for X).

**Facebook Page + Instagram (one-time, ~15 min, free):**
1. Instagram must be a **Professional** account (Creator or Business) **linked to your Facebook Page** (Instagram → Settings → Accounts Center, or Page settings → Linked accounts).
2. developers.facebook.com → **My Apps → Create app** → use case *"Manage everything on your Page"* plus *"Manage messaging & content on Instagram"* (or type **Business**).
3. App settings → Basic: copy **App ID** and **App secret**. Add the privacy policy URL `https://github.com/discoverymosti/silent-stories/blob/main/PRIVACY.md`.
4. **Tools → Graph API Explorer:** choose your app, *Get User Access Token* with `pages_show_list, pages_read_engagement, pages_manage_posts, instagram_basic, instagram_content_publish, business_management`, then **Generate Access Token** and approve your Page + Instagram.
5. GitHub secrets: `META_APP_ID`, `META_APP_SECRET`, `META_USER_TOKEN` (the token from step 4).
6. **Actions → Connect Facebook & Instagram → Run workflow**, channel `main` (Entertainment) or `tech`. Each channel has its own Page and Instagram; connect each one once. The Page is found by its name (`META_PAGE_NAME`, `TECH_META_PAGE_NAME`). The log shows the Page and @instagram it connected. It saves a non-expiring Page token encrypted as `meta_token.enc` (Tech: in `channels/tech/`); you can then delete `META_USER_TOKEN`.
7. Switch the app to **Live** (top bar) so posts are public.

**X (one-time, ~10 min; not connected now):** X has had no free tier for new developers since February 2026: posts are paid from credits bought in advance. Check the price first.
1. developer.x.com → sign up → your Project's App → **User authentication settings**: *Read and write*.
2. **Keys and tokens:** copy *API Key*, *API Key Secret*, then generate *Access Token* and *Secret* (after setting Read and write).
3. GitHub secrets: `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_SECRET`.

## The long videos: films and deep dives
| | Film (Entertainment) | Deep dive (Tech) |
|---|---|---|
| When | Wednesday and Sunday, 14:00-18:00 IST | Saturday, 14:00-18:00 US Eastern |
| Length | about 8 minutes, 44-54 scenes | about 3 minutes, 18-24 scenes |
| What | one story, narrated in Hindi | one technology: what it is, how it works, where you use it, what people get wrong, what comes next |
| Look | the living painting (see below) | an open notebook drawn by code: each scene's drawing on the left page, its note written by hand on the right one, and Bit reading along |
| Queue | `films.txt`, lines like `drama \| idea` | `channels/tech/films.txt`, lines like `deepdive \| topic` |

Both are widescreen (16:9) and go out as normal videos. On such a day the long video is the only upload; the evening Short goes out only if no long video was uploaded (`FILM_DAY_SHORTS=1` = Shorts as well). Run one now: the channel's Publish workflow → Run workflow → format: `film`.

**Teasers:** right after a film is up, the same run cuts 2-3 vertical Shorts of about 50 seconds from it, with its own pictures and narration, never from its last fifth. Their description links to the film; in `done.txt` they are marked `teaser`. The run's page has a YouTube Studio link for each teaser, where you can set the film as *Related video*. `TEASERS=0` = none. Deep dives have no teasers.

### How films stay consistent (film-crew workflow)
1. **Blueprint first:** the AI writes the story, then fixes the **cast** (face, clothes) and the **places** (light, time of day).
2. **Structured shots:** every scene names its shot type, action, cast, place and camera move. The request to the picture AI repeats the fixed descriptions word for word.
3. **Colour:** the painted paper has its own colour for each place and time of day.

## The living Madhubani painting (Entertainment)
Every Entertainment video is a **Madhubani folk painting that is being painted while the story is told**.
- **The picture:** the AI paints only the people and things of a scene on plain paper. `scripts/folk.py` adds the rest: coloured paper that fits the mood and time of day, a double line around the figures, and flowers, leaves, birds and fish that open and sway (`FOLK_PAINT=0` = off).
- **The opening:** a Short starts as an ink drawing and the colour flows in during the first second and a half (`FOLK_OPENING=0` = off).
- **The frame:** a border with the channel's name is coloured piece by piece as the story goes on, and is complete at the end (`FOLK_FRAME=0` = off).
- **Rangi:** the parrot sits on the frame, moves his beak with the voice, flaps a wing now and then and waves at the end. He is there for a whole Short, and in the first and last 14 seconds of a film. He changes sides when a face is in his corner (`RANGI_ON_FRAME=0` = the AI draws him into the pictures; `CHANNEL_HOST=0` = no Rangi).
- **The boards:** the closing line of a Short, the words on a cover and a film's title stand on painted boards. A board stands where it hides no face; on a cover it gets smaller before it covers one.
- The Hindi letters are drawn larger than the font's own size (`HINDI_TEXT_SCALE`).
- All of this is drawn by code and costs nothing. When a step fails, the video is made the plain way. Another look in `MAIN_LOOK` switches all of it off.

## Cartoon / animation look
Nothing looks like a photo of real people. Each channel keeps one look, so viewers recognise it: the folk painting (Entertainment) and drawings made by code (Tech). AI pictures can have other looks: set the variable `MAIN_LOOK` (Entertainment) or `TECH_VISUAL_STYLE` (Tech, used when something can't be drawn by code), or fill in the field *look* of the Run workflow form for one Entertainment video:

| Name | Look |
|---|---|
| `madhubani` *(Entertainment)* | the living Madhubani painting described above |
| `cartoon` *(Tech's AI pictures)* | 3D animated family-film cartoon: big expressive eyes, rounded shapes, vivid colours |
| `2d` | flat 2D hand-drawn cartoon with bold outlines |
| `anime` | anime line art and cel shading |
| `storybook` | watercolour children's-book illustration |
| `clay` | stop-motion claymation |
| `comic` | comic-book ink and halftone |
| `semi_real` | painted people with natural faces and proportions |
| `poster` | hand-painted Indian film poster |
| `collage` | paper cut-outs and old photo pieces on a desk |
| `real` | realistic film look with invented people |
| any other text | used as your own description of a look |

`STYLE_TEST` gives one of each day's two Entertainment Shorts a second look, to compare the views (`style_test.txt`; off since 2 January 2027).

What all looks with AI pictures share:
- **Built to hold attention:** every shot shows one clear emotion or action, scene 1 opens in the middle of the action, and there is a surprise in the middle and a bigger one at the end.
- **Movement:** the camera moves, strong moments get a second picture of the same scene a moment later, and a few scenes become short moving clips (`ACTION_CLIPS`).
- **Every picture is checked** for extra arms and legs, doubled people and garbled writing, by Claude (paid tier) and a free Gemini model, and drawn again if it is broken. If more than a quarter stay broken, the video is not made.
- **A missing picture** is replaced by another part of a neighbouring one. If too many are missing (`MAX_FALLBACK_SCENES`), the video is not uploaded.
- **No real people as a fallback either:** stock clips are used only without the folk painting, and then only *animation* clips from Pixabay.

## Narration in your own voice
YouTube's *reused content* review looks for original commentary. So each video has a narration written as storytelling (not a description of the pictures) and spoken in **your voice**.
- **One clip, every video:** upload 15-30 seconds of your voice once as `voice/sample.mp3` (see `voice/README.md`). Free software on GitHub's computer then speaks every narration in that voice. Each picture changes when its sentence starts, and the music drops under the voice. Hear it first with the **Test my cloned voice** workflow.
- **No sample, no upload:** without the sample, or if the voice can't be made, nothing is published (the story stays queued). `NARRATION=off` brings back the silent videos.
- **Hindi and English:** the Entertainment channel is Hindi in everything: voice, short texts on screen, titles, descriptions and covers. Tech is American English (`NARRATION_LANGUAGE`, `TECH_NARRATION_LANGUAGE`).
- **About one minute:** a Short's narration is written for 55 seconds of speech (`SHORT_SECONDS`), at the pace your cloned voice really speaks. That pace is measured on every video and kept in `voice/pace.txt` (Tech: `channels/tech/voice/pace.txt`). Long pauses are shortened, and lines that still run long are spoken up to 7% faster at the same pitch. The voice is not filtered.
- **A bad line is said again:** when it is far too long or short for its words (`VOICE_LENGTH_CHECK`) or far too high or low (`VOICE_PITCH_TAKES`). How lively the voice speaks is set with `VOICE_CFG`, `VOICE_EXAGGERATION` and `VOICE_TEMPERATURE`: change one, then listen with *Test my cloned voice*.
- **A failed run loses no voice:** lines already spoken are used again by the next try (`KEEP_VOICE`).
- **One voice, many characters:** on the Entertainment channel, characters speak 2-3 short lines in a Short and 10-14 in a film. It is still your voice, moved only slightly higher or lower. `CHARACTER_VOICES=stock` = other AI voices, `off` = the narrator tells everything.
- **Or really record it:** `NARRATION=record` writes a script per upcoming video into `voice/<story>/script.md`; you upload your reading into that folder and the video is timed to it. A real recording is the strongest proof of original work for YouTube's reviewers.
- A narrated channel does not get approved automatically: fewer, better videos and removing the most template-like old uploads matter too.

## Growth features
- **Titles for people who understand the video:** on the Hindi channel, phones set to English show the same Hindi title in Latin letters (Hinglish). `HINGLISH_TITLES=0` = an English translation instead. Tech titles are not translated.
- **Title and cover checked together:** three titles with their cover words are written and the best pair is kept (`TITLE_CHECK`): the subject first, at most 60 characters, 2-4 cover words that add something new, no shouting or vague hype. Rules adapted from [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) (MIT).
- **Cover of a Short:** made from the first scene (Tech: from the best drawing). YouTube takes it only after it has processed the video, so a step after the upload waits up to 10 minutes and then sets it (`SHORTS_COVER=0` = off). Its words are Hindi on the Hindi channel (`COVER_LANGUAGE=english` = English).
- **The first two seconds** of a Short are judged by the AI and rewritten when they are weak (`HOOK_CHECK`).
- **Loop-friendly Shorts:** no black picture at the start or the end. The last shot is like the first and carries the closing line, so a replay runs on smoothly.
- **Learns from your results:** the writer of new ideas sees your most and least viewed videos. Every three days the differences are written down as short lessons for the next scripts (`lessons.json`). The log line "watch report" shows YouTube's own numbers; it needs the free YouTube Analytics API (`WATCH_REPORT=0` = off).
- **Length test (off):** one of each day's two Shorts can be about 35 seconds long; the watch report then compares both lengths (`LENGTH_TEST_SECONDS`, `TECH_LENGTH_TEST`).
- **Screenplay first, then checked:** the AI writes the plot before the shots. The code checks captions, look-alike shots and running time; if something is wrong, the AI rewrites the scenes once. Hindi lines are checked for he/she mistakes, Tech videos and explainers for wrong facts.

## Watermark
Every video carries the channel's name: painted on the frame (Entertainment), half-transparent at the top left (Tech Shorts), or written in the notebook (deep dives). Change it with `WATERMARK` and `TECH_WATERMARK` (`0` = no name; notebook: `TECH_CHANNEL_NAME`). For YouTube's clickable *subscribe* watermark, also upload your logo in YouTube Studio → Customisation → Branding → Video watermark.

## Daily use
### Ideas
- **The queue:** each line in `stories.txt` is one idea, `genre | idea`. The top line is made next; after the upload the line is removed and the link is written to `done.txt`. **Add your own** on github.com at any time. When fewer than 5 ideas are left (films: 2), the AI adds 10 new ones (films: 4) that don't repeat past videos.
- **Genres:** the Entertainment Shorts take the channel's own three in turn: `idiom` (a story that turns out to be about a Hindi saying), `choice` ("what would you do?") and `job` (a race against time in an unsung Indian job). Your own lines can also use the others: `comedy`, `romance`, `mystery`, `horror` (never gory), `adventure`, `drama`, `moral`, `explainer`, `fact` and more. The genre sets the plot, the tone and the music.
- **Series:** `series.json` holds seven series with fixed characters, e.g. *Jasoos Golgappa* (a village detective and his goat) and *Guddu Ke Kisse* (school and family comedy). A line such as `mystery | @jasoos The case of ...` makes an episode (the AI adds such lines itself only with `FORMAT_MIX=0`). Add your own series to the file the same way.
- **Passed over:** an idea too close to a recent video (`REPEAT_CHECK`), and one that failed three times (`STORY_TRIES`).
- **Stored screenplays:** `bank/` holds screenplays written ahead with the paid credit (Run workflow → *bank_write*). Those for long videos are used first; those for Shorts are a reserve for a day when no AI answers.

### Music
- **Royalty-free music that suits the story:** the AI chooses a recording from Kevin MacLeod's library (incompetech.com): no singing, and none of the channel's last 80 pieces (`music_used.txt`). It is free under Creative Commons Attribution 4.0. The licence asks for the credit line, which is added to the description automatically; that line is also what lets YouTube release a Content ID claim.
- **Your own tracks** in `music/` go first (see `music/README.md`).
- **Composed in code:** with `MUSIC_SOURCE=score`, or when the library can't be reached. Nothing to credit, nothing to claim.

### When the videos go out
| Channel | Window (viewers' time) | In India | Video |
|---|---|---|---|
| Entertainment | daily 11:00-15:00 and 18:00-22:00 IST | same | Shorts |
| Entertainment | Wednesday and Sunday 14:00-18:00 IST | same | film |
| Tech | daily 11:00-15:00 US Eastern | 21:30-01:30 | Short |
| Tech | daily 18:00-22:00 US Eastern | 04:30-08:30 the next morning | Short |
| Tech | Saturday 14:00-18:00 US Eastern | Sunday 00:30-04:30 | deep dive |

On a day with a long video the Shorts stay out (see *The long videos*). Each window opens about an hour before these viewers are most online. In American summer time the Tech windows are one hour earlier in India; that happens by itself.

**Never misses, never doubles:** several clocks start runs, and each run first asks `scripts/due.py`: is a window open, and is its video missing in `done.txt`? Only then is a video made, so starting a run is always safe. In the Actions list these runs are called *"Automatic: uploads only if a video is due"*; most of them finish in seconds with nothing to do. The clocks:
- **Exact timers:** scheduled tasks in claude.ai press *Run workflow* with **only_if_due** ticked. Entertainment: 11:10 and 18:10 IST daily, and 14:25 IST on Wednesday and Sunday. Tech: 11:20 and 18:20 New York time daily, and 14:25 on Saturday. They must belong to a session that has access to this repository; otherwise nothing starts. Pause or delete them under *Scheduled tasks* in claude.ai.
- **GitHub's own schedule** tries several times per window, but GitHub starts these runs hours late or not at all. A late one still counts for the window it was planned for.
- **Upload clock** (`clock.yml`), the backup: one line per hour that looks at both channels (`UPLOAD_CLOCK=0` = off).
- **A free cron service (optional):** create a fine-grained GitHub token (Settings → Developer settings → Fine-grained tokens → only this repo → *Contents: Read and write*), then on cron-job.org add a job every hour at :40 that sends `POST https://api.github.com/repos/discoverymosti/silent-stories/dispatches` with headers `Authorization: Bearer <token>`, `Accept: application/vnd.github+json` and body `{"event_type": "publish-tick"}`. One job serves both channels.

**Change windows:** edit `WINDOWS` in `scripts/due.py` (hours in the viewers' own time) and the `cron` lines in `.github/workflows/publish.yml` and `publish-tech.yml` (UTC), and move the exact timers.

### When something goes wrong
- **A failed upload** is started again after 30 minutes, at most twice (`retry.yml`, `AUTO_RETRY=0` = off). The next try uses the finished screenplay (`bank/retry/`) and the lines already spoken.
- **An upload that could not be written to `done.txt`** is read back from that run's log before the next video is made, so it is not made twice (`SAVE_CHECK=0` = off).
- **You edited a queue during a run:** both changes are kept: your new lines, and the run's used and added ideas (`.gitattributes`, `scripts/merge_queue.py`).

### Changes to the code
- **Safety check** (`check.yml`, `scripts/selfcheck.py`): runs on every push to a work branch. Do all scripts load for both channels? Are the workflow files valid? Does every setting reach the step that makes the video? Is an upload written down even when the first save is refused? Do the drawing and the painting code work? A red cross on the pull request = do not merge.
- **A preview on a work branch** keeps only its spending (`spend.txt`). Queues, voice pace and lessons stay as they were, so they don't clash with the live channel.

## Second channel: Discovery Mosti TECH
Narrated videos about technology in American English, from the same repo and with the same AI keys.
- **The look:** every Short is an animated diagram drawn by code (`scripts/diagram`), not by a picture AI: cream graph paper, ink and marker colours, handwritten labels (`TECH_LOOK=neon` = the earlier dark look, `TECH_LETTERS=plain` = a computer font). For up to 3 scenes the AI writes new animation code; if that code fails its trial, the ready-made diagram stays (`CUSTOM_SCENES`). Bit, a small robot, is in the corner (`TECH_HOST=0` = off; hashtag `#BitExplains`). If drawing is not possible, AI pictures are used.
- **The deep dive** (Saturday): an open notebook with a page for every chapter; the chapters also stand in the description, so YouTube shows them on the time line (`TECH_FILM_LOOK=pictures` = AI pictures, as before).
- **Genres:** in turn `hidden` (the secret job of a small detail), `spec` (one number on the box explained) and `ai` (why AI does something odd); and once a day `news`, a widely read story from the Hacker News front page, written from its article and with the source linked in the description. Only stories about technology itself are taken, no politics or company drama. Your own lines can also use `explainer`, `tip`, `product`, `list`, `myths`, `hacks` and `versus`.
- **Lists of free GitHub projects:** the line `repos | Free open-source projects on GitHub that replace paid apps` lists five or six real projects. Names and links come from GitHub and go into the description; none appears twice (`channels/tech/repos_used.txt`).
- **Spoken-word subtitles:** in Shorts the narration appears up to three words at a time, in step with the voice (`TECH_SUBTITLES=off` = short captions).
- **Accuracy:** no invented numbers or quotes, and the facts are checked before the video is made. Devices are generic: no logos, no real product photos.
- **Where:** queues, upload log and connections are in `channels/tech/`. Workflow: **Discovery Mosti TECH - Publish Short** (`publish-tech.yml`).
- **Safe:** a Tech upload is refused if the connected channel's name doesn't contain "TECH", so it can never land on DiscoveryMosti.
- **Connect it once:** Actions → **Connect YouTube channel** → *channel* = `tech` → Run (code empty) → open the link, **pick the Discovery Mosti TECH channel**, Allow → run again with *channel* = `tech` and the `localhost` address in *code*. The log must say `Connected channel: Discovery Mosti TECH`.

## Optional variables
Nothing has to be set: each variable has a working default. Change one in the repo under **Settings → Secrets and variables → Actions → Variables** (name exactly as below); delete it to go back to the default. It counts from the next run on. For a switch, `1` = on and `0` = off. "Empty" means: not set.

### Upload times and safety
| Variable | Default | What it does |
|---|---|---|
| `YT_PRIVACY` | `public` | Who sees a new upload. `private` = only you, until you publish it in YouTube Studio; such a video is not shared elsewhere. |
| `SHORTS_PER_DAY` | `2` | Shorts a day on each channel. `1` = only the evening Short, and none on days with a long video. |
| `FILM_DAY_SHORTS` | `0` | `0` = on days with a long video it is the only upload. `1` = the Shorts go out as well. |
| `SHORT_SECONDS` | `55` | Seconds of speech in a Short, 30 to 170. `55` makes a video of about one minute. |
| `LENGTH_TEST_SECONDS` | `0` | Entertainment: `30` = one of each day's two Shorts is only about 35 seconds long, to compare. `0` = off. |
| `TECH_LENGTH_TEST` | `0` | The same test on the Tech channel. |
| `UPLOAD_CLOCK` | `1` | The backup clock on GitHub that starts what is due. `0` = off. |
| `AUTO_RETRY` | `1` | A failed automatic upload is started again. `0` = off. |
| `RETRY_MAX` | `2` | How many times it is started again within four hours. |
| `RETRY_WAIT_MINUTES` | `30` | Minutes to wait before that. |
| `SAVE_CHECK` | `1` | Looks for an upload missing in `done.txt` and reads it back from the failed run's log. `0` = off. |
| `STORY_TRIES` | `3` | An idea that failed this many times lets the next one go first. `0` = off. |
| `MAX_FALLBACK_SCENES` | Short `2`, deep dive `4`, film `10` | A video with more scenes than this without a real picture is not uploaded. |
| `WATCH_REPORT` | `1` | Writes YouTube's own numbers of the last 28 days into the log. `0` = off. |

### Entertainment look
| Variable | Default | What it does |
|---|---|---|
| `MAIN_LOOK` | `madhubani` | The channel's look, a name from the [table of looks](#cartoon--animation-look) or your own description. |
| `FOLK_PAINT` | `1` | The painted ground with moving flowers, leaves, birds and fish. `0` = the plain pictures. |
| `ART_CREDIT` | `0` | `1` = a line in the description that names the art: inspired by the Madhubani (Mithila) painting of Bihar, made with AI and code. |
| `FOLK_OPENING` | `1` | A Short starts as an ink drawing that fills with colour. `0` = off; also off with `FOLK_PAINT=0`. |
| `FOLK_FRAME` | `1` | The painted frame with the channel's name. `0` = off. |
| `RANGI_ON_FRAME` | `1` | Rangi sits on the frame and moves his beak. `0` = the AI draws him into the pictures. |
| `CHANNEL_HOST` | `1` | Rangi the parrot. `0` = no Rangi at all. |
| `STYLE_TEST` | `0` | A second look, e.g. `poster`, for one of each day's two Shorts, to compare. `0` = off. |
| `STYLE_TEST_UNTIL` | `2027-01-16` | Last day of that test, as year-month-day. |
| `MAIN_TOON` | `0` | `1` = story Shorts are simple cartoons drawn by code instead of AI pictures. |
| `DIAGRAMS` | `1` | An `explainer` or `fact` Short may be drawn by code as diagrams when its pictures fail. `0` = never. |
| `FACT_DIAGRAMS` | `0` | `1` = such Shorts are always diagrams (needs `DIAGRAMS=1`). |
| `DIAGRAM_LOOK` | `neon` | How these diagrams look: `neon` (dark) or `notebook` (graph paper). |
| `TEASERS` | empty | Teaser Shorts cut from a film. Empty = 3 for a long film, else 2. `0` = none. |
| `TEASER_SHOTS` | `1` | For teaser scenes that are not painted (another look, or `FOLK_PAINT=0`): pictures are large and change about every 3 seconds. `0` = one small, whole picture per scene. |
| `HINDI_TEXT_SCALE` | `1.45` | Size of the Hindi letters in the video, 1 to 1.5. `0` = the earlier, smaller size. |
| `SUBTITLES` | `off` | `on` = every spoken word on screen, three at a time. `off` = short captions. |

### Tech look
| Variable | Default | What it does |
|---|---|---|
| `TECH_DIAGRAMS` | `1` | Shorts are diagrams drawn by code. `0` = AI pictures. |
| `TECH_LOOK` | `notebook` | The look of these diagrams: `notebook` (cream graph paper) or `neon` (dark). |
| `TECH_LETTERS` | `hand` | Words in the diagrams in the same handwriting as in the deep dive. `plain` = a computer font. |
| `TECH_FILM_LOOK` | `notebook` | The deep dive is an open notebook drawn by code. `pictures` = AI pictures, as before. |
| `TECH_VISUAL_STYLE` | `cartoon` | The look of the AI pictures, when they are used instead of drawings. |
| `TECH_HOST` | `1` | Bit, the small robot. `0` = off. |
| `CUSTOM_SCENES` | `3` | Scenes per Short with animation code written new by the AI (up to two more in a deep dive). `0` = only ready-made diagrams. |
| `FIRST_PICTURE` | `1` | The very first frame already shows the drawing. `0` = it starts empty. |
| `TECH_SUBTITLES` | `on` | The spoken words on screen, three at a time. `off` = short captions. |

### Pictures and clips
| Variable | Default | What it does |
|---|---|---|
| `VISUAL_MODE` | `ai` | `stock` = free stock clips instead of AI pictures. It has no effect on the Madhubani painting, which always uses AI pictures. |
| `GEMINI_IMAGE_MODEL` | empty | A fixed Gemini picture model (paid tier only). Empty = the newest. |
| `CF_WAIT_MIN` | Entertainment Short `75`, else `0` | When Cloudflare's free pictures are used up: minutes a run waits for new ones before it takes AI Horde's. Set to `0` = it never asks again. |
| `CF_FILM_BUDGET` | `0` | Entertainment: most neurons (Cloudflare's unit, 100-160 a picture) a film may use. `0` = no limit; with `FILM_DAY_SHORTS=1` the default is `2000`. |
| `CLAUDE_VISION` | `1` | In the paid tier Claude also checks the pictures. `0` = only the free Gemini models do. |
| `ACTION_CLIPS` | Short `3`, film `4` | Entertainment: scenes per video that become a short moving clip. `0` = none. |
| `CLIP_CHECK` | `1` | Moving clips are checked, and broken ones left out. `0` = off. |
| `VIDU_BUDGET_USD` | `25` | Most the paid clips of both channels may cost in a month, in US dollars. `0` = no paid clips. |
| `VIDU_MODEL` | `seedance2_mini` | The AI model for the paid clips (`VIDU_API_KEY`). |
| `I2V_ON` | empty | `1` = use the Magic Hour key `I2V_API_KEY` for clips. Empty = not used. |
| `I2V_MODEL` | `minimax-h3` | The AI model for the Magic Hour clips. |
| `SHORT_THUMB_PICTURE` | `0` | Entertainment: `1` = a Short's cover gets its own picture. `0` = the cover is made from the first scene. |

### Voice and sound
| Variable | Default | What it does |
|---|---|---|
| `NARRATION` | `clone` | `clone` = your cloned voice. `record` = you record each video. `optional` = the same, but silent without a recording. `off` = silent videos. |
| `NARRATION_LANGUAGE` | `Hindi` | Language of the Entertainment channel. |
| `TECH_NARRATION_LANGUAGE` | `English` | Language of the Tech channel. |
| `TECH_NARRATOR_VOICE` | `own` | `own` = your voice. `stock` = the voice model's own American voice. |
| `CHARACTER_VOICES` | `own` | Entertainment: characters speak in your voice, slightly shifted. `stock` = other AI voices. `off` = the narrator tells everything. |
| `VOICE_AHEAD` | `3` | Only with `NARRATION=record` or `optional`: scripts kept ready for you to record. |
| `VOICE_CFG` | empty = `0.3` | 0 to 1. Higher = closer to the way you speak in the sample. |
| `VOICE_EXAGGERATION` | empty = `0.75` | 0.25 to 1. Higher = more expressive, but less steady. |
| `VOICE_TEMPERATURE` | empty = `0.9` | Lower = calmer and more even, higher = livelier. |
| `VOICE_LENGTH_CHECK` | `1` | A line much shorter or longer than its text needs is spoken again. `0` = only very wrong ones. |
| `VOICE_PITCH_TAKES` | empty = `2` | How many more times a line that is far too high or low is spoken again. `0` = off. |
| `KEEP_VOICE` | `1` | Lines already spoken by a failed run are used by the next try. `0` = off. |
| `VOICE_MODEL_REV` | empty | The version of the voice model. Empty = one fixed version, so the voice never changes by itself. `main` = always the newest. |
| `MUSIC_SOURCE` | `library` | `library` = royalty-free recordings with credit. `score` = music composed in code. |
| `SOUND_FX` | `0` | Entertainment: `1` = one sound effect per scene (needs `FREESOUND_API_KEY`). `0` = only voice and music. |
| `AMBIENCE` | `0` | `1` = also the sound of the place, such as rain or a market (needs `SOUND_FX=1`). |

### Text, titles and covers
| Variable | Default | What it does |
|---|---|---|
| `FORMAT_MIX` | `1` | Each channel's own three genres for new Short ideas. `0` = the earlier mix of many genres and series. |
| `REPEAT_CHECK` | `1` | Ideas too close to a recent video are passed over. `0` = off. |
| `NEWS_ARTICLE` | `1` | The Tech news Short is written from the whole article. `0` = from its headline only. |
| `HOOK_CHECK` | `1` | The first two seconds of a Short are judged and improved. `0` = off. |
| `TITLE_CHECK` | `1` | Three titles are written and the best one is kept. `0` = the first title stays, unless it breaks a rule. |
| `COVER_LANGUAGE` | empty = `hindi` | Language of the words on Hindi covers. `english` = English. |
| `SHORTS_COVER` | `1` | The cover of a Short is set after YouTube has processed the video. `0` = off; YouTube then shows a picture from the middle. |
| `HINGLISH_TITLES` | `1` | Phones set to English see the Hindi title in Latin letters. `0` = an English translation. |
| `YT_LANGUAGES` | empty | Entertainment: languages of extra titles, e.g. `en,es`. Empty = what suits the voice. `0` = none. |
| `TECH_YT_LANGUAGES` | empty | The same for Tech. Empty = none. |
| `CHANNEL_NAME` | `DiscoveryMosti` | The Entertainment channel's name in texts, tags and on a film's cards. |
| `TECH_CHANNEL_NAME` | `Discovery Mosti TECH` | The same for Tech; also the name in the notebook of a deep dive. |
| `CHANNEL_HASHTAG` | `#DiscoveryMosti` | Hashtag in every Entertainment description. |
| `TECH_CHANNEL_HASHTAG` | `#DiscoveryMostiTECH` | Hashtag in every Tech description. |
| `WATERMARK` | `DiscoveryMosti` | The name on the painted frame (or on the picture). `0` = no name. |
| `TECH_WATERMARK` | `DiscoveryMosti TECH` | The name on the Tech Shorts. `0` = no name. |
| `YT_CATEGORY` | empty | YouTube category number for both channels. Empty = 24 (Entertainment) and 28 (Science & Technology). |

### Writers and money
| Variable | Default | What it does |
|---|---|---|
| `AI_TIER` | `auto` | `free` = never pay. `paid` = paid AI now, within the limits below. `auto` = paid only once the channel earns. |
| `FREE_ONLY` | empty | `true` = emergency switch: everything free, whatever else is set. |
| `PAID_UNTIL` | empty | Last day for paid AI, as year-month-day, e.g. `2027-01-16`. Empty = no last day. |
| `PAID_BUDGET_USD` | `85` | Most the paid AI may cost in a calendar month, in US dollars. |
| `PAID_CREDIT_USD` | `165` | Most Claude may cost in all months together (the size of your credit). |
| `PAID_MIN_REVENUE_USD` | `20` | With `AI_TIER=auto`: YouTube earnings of the last 28 days from which paid AI is used. |
| `PAID_HEAVY` | `1` | Claude does every text step. `0` = only ideas and screenplays. |
| `CLAUDE_MODEL` | `claude-opus-5-5` | The Claude model of the paid tier. `claude-fable-5-1` is stronger, but costs about 2.5 times as much. |
| `CODING_MODEL` | `claude-sonnet-5-5` | The model used with the AIReiter Coding Plan. |
| `GEMINI_MODEL` | empty | A fixed Gemini text model. Empty = the newest free ones. |
| `BANK_RESERVE_USD` | `8` | Credit kept for the uploads when screenplays are written ahead. |

### Sharing
| Variable | Default | What it does |
|---|---|---|
| `META_PAGE_NAME` | `DiscoveryMosti` | Name of the Facebook Page to connect for Entertainment. |
| `TECH_META_PAGE_NAME` | `Discovery Mosti TECH` | Name of the Facebook Page to connect for Tech. |
| `IG_PUBLIC_COPY` | empty = `1` | Instagram fetches the video from a public copy on this repo's release page, deleted again after some minutes. `0` = it is sent directly. |
| `SOCIAL_TEASERS` | empty = `1` | How many of a film's teasers also go to Instagram and Facebook. `0` = none. |

## Copyright-safe by design
- **Pictures:** made by AI or drawn by code for each video. Stock clips are only a last resort; Pixabay and Pexels allow commercial use without a credit. The fonts and icons of the drawings and the Hindi font are free to use (licence files in `scripts/diagram` and `scripts/fonts`). The small face finder that keeps the title board off the faces (`scripts/faces.py`, YuNet) is free too (BSD licence, next to it).
- **Music:** free to use with the credit line, composed in code, or your own.
- **AI disclosure:** a video with AI pictures is uploaded with YouTube's mark *altered or synthetic content*, as YouTube requires.
- **Quality gate:** a video with too many missing or broken pictures is not uploaded.
- Your own covers need a phone-verified channel: youtube.com/verify

## Monthly cost
Everything is free except the AI that writes. At the moment (January 2027) Claude writes and checks both channels from an API credit: about $2-3 a day together, until 16 January 2027 (`PAID_UNTIL`). After that day the prepaid Coding Plan (AIReiter) and the free services write, and the credit is not touched any more.

| Service | Used for | Free allowance | These channels use | Cost |
|---|---|---|---|---|
| GitHub Actions | making and uploading the videos | no limit for a **public** repo | about 5,600 minutes a month | free |
| Claude | ideas, screenplays, checks, translations | none | about $0.60-1 per Short, $2 per film screenplay | from the credit, within your limits |
| AIReiter Coding Plan | ideas and screenplays when Claude is off | none | up to its weekly or monthly limit | prepaid |
| Gemini API (free tier) | checks the pictures, backup writer | a number of requests per day | some requests per video | free |
| Cloudflare Workers AI (FLUX) | nearly all AI pictures | 10,000 neurons (its unit; a picture takes 100-160) in 24-25 hours | about 15 pictures per Short, 60 per film (almost the whole allowance); none for Tech | free |
| YouTube Data API, Google sign-in | uploads and covers | about 100 uploads a day; no billing account needed | 3-6 uploads a day | free |
| Meta Graph API | Instagram and Facebook | 50 Instagram posts in 24 hours | about 2 posts a day per channel | free |
| Music | library recordings, or composed in code | - | - | free (credit line) |

### Free AI backups (optional, all free tiers, no card)
If one service is busy or used up, the next one takes over by itself. Add any of these as repository secrets; leave out the ones you don't want.

| Secret | Used for | Where to get it (free) |
|---|---|---|
| `GROQ_API_KEY` | text (fast open models) | console.groq.com → API Keys |
| `OPENROUTER_API_KEY` | text (only `:free` models) | openrouter.ai → Keys |
| `OLLAMA_API_KEY` | text (open models hosted by Ollama) | ollama.com → sign in → Settings → Keys |
| `HF_TOKEN` | pictures (small free monthly credit); more free time for moving clips | huggingface.co → Settings → Access Tokens (Read) |
| `TOGETHER_API_KEY` | pictures (`FLUX.1-schnell-Free`) | api.together.ai → API Keys |
| `POLLINATIONS_TOKEN` | pictures and text (without a token only very few pictures) | auth.pollinations.ai → sign in → API token |
| `AI_HORDE_KEY` | pictures: a better place in AI Horde's queue (works without a key too) | aihorde.net → Register |

- **Order for text:** Claude (paid tier) → AIReiter Coding Plan (ideas and screenplays) → Gemini → Groq → OpenRouter → Ollama → Pollinations → Cloudflare. Of Gemini only the free models are asked: the newest Flash, then Flash-Lite and Gemma, each with its own daily quota.
- **Order for pictures:** Gemini (only with billing, see below) → Cloudflare **FLUX.2 [klein] 4B** (a film's thumbnail gets the better 9B, about 1,360 neurons) → Hugging Face → Together → Pollinations → **AI Horde** (volunteers' computers; only models whose licence allows commercial use). AI Horde's pictures look a little different, so an Entertainment Short first waits up to 75 minutes for Cloudflare (`CF_WAIT_MIN`).
- **Order for moving clips:** Magic Hour (`I2V_ON=1`) → AIReiter credit (`VIDU_API_KEY`) → a free Hugging Face service.

Run **Actions → Check free AI providers** to see which keys work.

**What can cost money:** only Claude, Gemini pictures and the prepaid services, each within its limit. Cloudflare's free plan stops at its limit and charges nothing (its paid plan costs $5 a month). Making the repo **private** would cost about $20-25 a month: GitHub Free includes 2,000 minutes, then a minute costs about $0.006. Never add a payment method you don't intend to use.

### Paid AI later: switches on by itself once the channel earns
`AI_TIER` decides who writes: `free` = never pay. `paid` = paid AI now, within the limits. `auto` (the default) = free until YouTube's earnings of the last 28 days reach `PAID_MIN_REVENUE_USD`, and free again if they drop. The earnings are only read, never printed or saved, because the logs of a public repository are public.

**The limits:** every paid call is written to `spend.txt` with its estimated cost. Paid AI stops for the rest of the month at `PAID_BUDGET_USD`, for good when Claude has cost `PAID_CREDIT_USD` in all, and after the day `PAID_UNTIL`. The next writer in the order above goes on. `FREE_ONLY=true` is the emergency switch.

| Paid model | Does | Needs (only you can add it) | Approx. cost |
|---|---|---|---|
| Claude Opus 5.5 | every text step, and checks the pictures | `ANTHROPIC_API_KEY` secret with credit | $0.60-1 per Short, $2 per film screenplay |
| Gemini image model *(not in use)* | draws the pictures | billing on the Google Cloud project of `GEMINI_API_KEY` | about $0.07 per picture, at most $10 a month |

1. Google Cloud console (the project of your YouTube OAuth client) → APIs & Services → Library → enable **YouTube Analytics API**.
2. Actions → **Connect YouTube channel**, twice as in the setup. The sign-in also asks to *view monetary YouTube Analytics reports*: allow it. (Steps 1 and 2 are needed for `auto`.)
3. Add the `ANTHROPIC_API_KEY` secret, and set a monthly spend limit in the Anthropic Console as a second guard. Optional: billing for Gemini pictures, with a Google Cloud budget alert.
4. Run **Actions → Check free AI providers**: the second row shows `AI tier PAID` or `AI tier FREE`, the log above it says why.

## Good to know
- **Unverified API project:** YouTube may lock API uploads to *private* until your Google Cloud project passes the [YouTube API audit](https://support.google.com/youtube/contact/yt_api_form). Until then, switch each video to public in YouTube Studio (one click), or send in the audit form. (In January 2027 uploads are public.)
- **Reused content policy:** YouTube does not pay for low-effort mass-produced videos. Keep ideas original, watch the previews, and mix in some hand-made Shorts. To earn, a channel needs 1,000 subscribers and, in addition, 10 million Shorts views in 90 days or 4,000 hours of watch time on long videos in 12 months.
- **Other apps:** the same `short.mp4` (in the run's Artifacts) also works on TikTok.
