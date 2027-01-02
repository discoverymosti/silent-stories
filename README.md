# Silent Stories 🎬

Automated YouTube Shorts channel: stories told as **cartoon animation** (no real or photorealistic people), **narrated in the owner's own voice**, with short captions and music.

```
stories.txt ─► Gemini: storyboard + SEO/SMO ─► AI cartoon images per scene (Gemini → Cloudflare FLUX → Pollinations,
                                               stock footage fallback)
           ─► auto-edit: floating camera moves, snappy transitions, bright cartoon look, pop-in captions, original music
           ─► AI thumbnail ─► YouTube Short with title/description/hashtags/tags (one per window: 01-07 UTC Mon-Sat and 14-20 UTC daily)
```

## One-time setup (≈25 min)

### 1. API keys → GitHub secrets
Repo → **Settings → Secrets and variables → Actions → New repository secret**

| Secret | Get it from | Cost |
|---|---|---|
| `GEMINI_API_KEY` | aistudio.google.com → Get API key | free tier |
| `ANTHROPIC_API_KEY` *(optional, paid tier only: see [Paid AI later](#paid-ai-later-switches-on-by-itself-once-the-channel-earns))* | console.anthropic.com → API Keys | ≈ $0.15–0.30 per video |
| `FREESOUND_API_KEY` *(optional: film sound design)* | freesound.org → sign up → freesound.org/apiv2/apply (free) | free: CC0 sound effects and ambience under the story, no credit needed |
| `CF_ACCOUNT_ID` / `CF_API_TOKEN` *(recommended: AI images when Gemini's free image quota is 0)* | dash.cloudflare.com → **Workers AI** → *Use REST API*: copy the Account ID, click *Create a Workers AI API Token* | free daily allowance |
| `POLLINATIONS_TOKEN` *(optional)* | auth.pollinations.ai (anonymous use now returns 402) | free tier |
| `PIXABAY_API_KEY` *(optional fallback)* | pixabay.com/api/docs (sign in, key is shown on the page) | free |
| `PEXELS_API_KEY` *(optional extra source)* | pexels.com/api | free |
| `YT_CLIENT_ID` / `YT_CLIENT_SECRET` / `YT_REFRESH_TOKEN` | step 2 | free |

### 2. Connect your YouTube channel
**No computer needed:** Actions → **Connect YouTube channel** → Run workflow (leave *code* empty). Open the sign-in link from the log, tap Allow, copy the `http://localhost/?code=...` address you land on, then run the workflow again with it pasted into *code*. The log shows your channel name; the token is saved encrypted as `yt_token.enc`. (Web OAuth clients need `http://localhost` under *Authorized redirect URIs*.) If the log warns that Google will end the connection in a few days, your OAuth consent screen is still in *Testing*: Google Cloud → **OAuth consent screen → Publish app**, then connect again. Every run also checks the connection first and stops early, before using any AI quota, if it has expired.

**Or on your computer:**
```bash
git clone https://github.com/discoverymosti/silent-stories && cd silent-stories
pip install google-auth-oauthlib google-api-python-client
python scripts/connect_youtube.py
```
The file's header walks you through the Google Cloud console (enable YouTube Data API v3, create a Desktop OAuth client, **publish the consent screen**). The script prints your channel name plus the 3 secrets.

### 3. Preview
**Actions → Silent Stories - Publish Short → Run workflow** (keep *Preview only* ticked). After about 3 minutes, download `short-N` from the run's Artifacts.

### 4. Go live
- Run once with *Preview only* unticked. The Short uploads as **public** and from then on it posts on its own in every window.
- Want to review videos first? Repo → Settings → Variables → add `YT_PRIVACY` = `private`, then publish each one in YouTube Studio.
- If the log says *YouTube keeps this video private although public was asked*, your Google Cloud project still needs YouTube's API audit (see *Good to know*).

## Cross-posting: Instagram, Facebook Page, X
After each **public** YouTube upload the workflow also posts:
- **Instagram:** the Short as a Reel (films stay on YouTube/Facebook, Reels are vertical)
- **Facebook Page:** the Short as a Page Reel, the weekly film as a Page video
- **X:** title + hashtags + YouTube link

Nothing is cross-posted while the YouTube video is private (`YT_PRIVACY` = `private`, or YouTube locked it), so review uploads stay private. Each platform is optional and a failure on one never stops the others.

**Facebook Page + Instagram (one-time, ~15 min, free):**
1. Instagram must be a **Professional** account (Creator or Business) **linked to your Facebook Page** (Instagram → Settings → Accounts Center, or Page settings → Linked accounts).
2. developers.facebook.com → **My Apps → Create app** → use case *"Manage everything on your Page"* plus *"Manage messaging & content on Instagram"* (or type **Business**).
3. App settings → Basic: copy **App ID** and **App secret**. Add the privacy policy URL `https://github.com/discoverymosti/silent-stories/blob/main/PRIVACY.md`.
4. **Tools → Graph API Explorer:** choose your app, *Get User Access Token* with `pages_show_list, pages_read_engagement, pages_manage_posts, instagram_basic, instagram_content_publish, business_management`, then **Generate Access Token** and approve your Page + Instagram.
5. GitHub secrets: `META_APP_ID`, `META_APP_SECRET`, `META_USER_TOKEN` (the token from step 4). Optional variable `META_PAGE_NAME` if you manage several Pages.
6. **Actions → Connect Facebook & Instagram → Run workflow**, channel `main` (the Entertainment channel) or `tech` (the Tech channel; its Page is chosen with the variable `TECH_META_PAGE_NAME`). Each channel can have its own Page and Instagram; connect each one once. The log shows the Page and @instagram it connected. It saves a non-expiring Page token encrypted as `meta_token.enc`; you can then delete `META_USER_TOKEN`.
7. Switch the app to **Live** (top bar) so posts are public.

**X (one-time, ~10 min):**
1. developer.x.com → sign up for the **Free** tier → your Project's App → **User authentication settings**: *Read and write*.
2. **Keys and tokens:** copy *API Key*, *API Key Secret*, then generate *Access Token* and *Secret* (after setting Read and write).
3. GitHub secrets: `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_SECRET`.

## Weekly short film
Every **Sunday between 16:00 and 22:00 UTC** (from 12:00 New York, 17:00 Paris, 21:30 India) the same workflow makes a **~3 minute widescreen (16:9) silent short film**: 18-24 AI scenes in three acts, captions, original score, watermark and thumbnail. It uploads as a normal video (not a Short), from the queue in `films.txt`.
Run one now: **Actions → Silent Stories - Publish Short → Run workflow → format: film**.

### How films stay consistent (film-crew workflow)
1. **Blueprint first:** the AI writes the story, then saves **cast** elements (fixed look, clothes) and **location** elements (fixed place, light, time of day).
2. **Structured shots:** every scene is labelled data: shot type, action, cast, location, lighting and camera move. It becomes a labelled prompt that repeats the exact saved descriptions.
3. **One colour grade per film** (warm, cool, teal-orange, golden, muted or noir) is applied to every shot so they cut together.

## The living Madhubani painting (Entertainment)
Every Entertainment video, Short, film and teaser, is a **Madhubani folk painting that is being painted while the story is told**. This is the channel's own look; no other part of the video is a template from elsewhere.
- **The picture:** the AI paints only the people and things of the scene on plain coloured paper (`VISUAL_STYLE=madhubani`). `scripts/folk.py` then paints the paper itself: coloured ground that fits the mood and time of day, a striped outline around the figures, and flowers, leaves, birds and fish that grow in and sway (`FOLK_PAINT=0` = the earlier detailed pictures).
- **The opening:** a Short starts as an ink drawing and the colour flows in during the first second and a half (`FOLK_OPENING=0` = off).
- **The frame:** a Madhubani border with the channel's name is painted around the video piece by piece as the story goes on, and is complete at the end (`FOLK_FRAME=0` = off).
- **Rangi:** the parrot sits on a branch of that frame, turns to the picture, moves the beak with the voice and waves at the end. Rangi moves to the other side when a face is in that corner (`RANGI_ON_FRAME=0` = Rangi is drawn into the pictures as before; `CHANNEL_HOST=0` = no Rangi).
- All of it is drawn by code, costs nothing, and is best effort: when a step fails the video is made the plain way.
- `VISUAL_STYLE` (or `MAIN_LOOK`) set to another look from the table below switches all of this off.

## Cartoon / animation look
Every video is animation, never real or photorealistic people. One look is used for the whole channel so viewers recognise it. The Entertainment channel uses the folk painting above; TECH Shorts are animated diagrams drawn by code (`scripts/diagram`), and its films use `cartoon`. The other looks can be chosen at any time:

| `VISUAL_STYLE` variable | Look |
|---|---|
| `madhubani` *(Entertainment channel)* | the living Madhubani painting described above |
| `poster` | hand-painted Indian film poster |
| `2d` | flat 2D hand-drawn cartoon with bold outlines |
| `cartoon` *(TECH channel)* | 3D animated family-film cartoon: big expressive eyes, rounded shapes, vivid colours |
| `anime` | anime line art and cel shading |
| `storybook` | watercolour children's-book illustration |
| `clay` | stop-motion claymation |
| `comic` | comic-book ink and halftone |
| any other text | used as your own style description |
| `real` | the earlier live-action film look |

What the cartoon mode changes:
- **Characters:** the storyboard designs 1-3 cartoon characters (stylized people, animals, robots or objects that come alive) with a fixed design and one signature feature, repeated word for word in every shot.
- **Built to hold attention:** every shot must show one big, readable emotion or action, something visibly changes in each scene, scene 1 opens mid-action, and there is a surprise in the middle and a bigger one at the end.
- **Edit:** clean saturated colours (no film grain or vignette), stronger camera moves with a gentle float so stills feel alive, slide and circle transitions on Shorts, captions that pop in with a bounce.
- **No real people as a fallback either:** if AI images fail, only Pixabay *animation* clips are used (Pexels is skipped, it has no animation filter).
- The TECH channel has its own variable, `TECH_VISUAL_STYLE` (default `cartoon`).

## Narration in your own voice
YouTube's *reused content* review looks for original commentary, so videos are no longer silent: each one has a narration written as storytelling (not a description of the pictures) and spoken in **your voice**.
- **Hindi and English:** the main (entertainment) channel is narrated in Hindi, the TECH channel in English (`NARRATION_LANGUAGE`, `TECH_NARRATION_LANGUAGE`). On-screen captions, titles and descriptions stay in English, with the translated titles as before.
- **About 50 seconds:** a Short's narration is written to fill 46 seconds of speech at the pace your cloned voice really speaks. That pace is measured on every narrated video and kept per channel in `voice/pace.txt` (`channels/tech/voice/pace.txt` for TECH), so the word count settles on the right length by itself; a script that is far too short or too long is sent back to be rewritten. Also: pauses longer than a breath are closed up, and if the lines still run long they are spoken up to 7% brisker (same pitch). The voice itself is not filtered, so it stays as close to your sample as the model makes it; tune it by ear with the `VOICE_CFG`, `VOICE_EXAGGERATION` and `VOICE_TEMPERATURE` variables (the *Test my cloned voice* workflow speaks one sentence in several settings to compare).
- **One voice, many characters:** every word is your cloned voice; when a character speaks it is still your voice, shifted only slightly for the kind of character. With `CHARACTER_VOICES=stock`, on the main channel two or three short lines per story are spoken by the characters in other AI voices (man, woman, child, elder, creature, giant), human or cartoon-like, while you stay the narrator; see `voice/README.md` to give a character a voice of your choice, or set `CHARACTER_VOICES=off`.
- **One clip, every video:** upload 15-30 seconds of your voice once as `voice/sample.mp3` (see `voice/README.md`). AI then speaks every narration in that voice, each picture changes exactly when its sentence starts, and the music drops under the voice. Hear it first with the **Test my cloned voice** workflow.
- **No sample, no upload:** until the sample is there, or if the voice can't be made in a run, nothing is published (the story stays queued). `NARRATION=off` brings back the silent videos.
- **Or really record it:** `NARRATION=record` writes a script per upcoming video into `voice/<story>/script.md`; you upload your reading into that folder and the video is timed to it. A real recording is the strongest proof of original work for YouTube's reviewers.
- The weekly film's teaser Short is skipped while narration is on (it reused the film's pictures without a voice).
- A narrated channel does not get approved automatically: fewer, better videos and removing the most template-like old uploads matter too.

## Growth features
- **Titles for people who understand the video:** a silent video carries its title and description in eight languages (YouTube localizations). A narrated video is for people who understand the voice: an English one has no translations, a Hindi one gets the same Hindi title in Latin letters (Hinglish) for phones set to English. `HINGLISH_TITLES=0` = an English translation instead; `YT_LANGUAGES` (TECH: `TECH_YT_LANGUAGES`) sets your own list, e.g. `es,pt,hi`.
- **Cover of a Short:** YouTube shows it only when it is set after the video has been processed, so a step after the upload waits for that and sets it (`SHORTS_COVER=0` = off). Its words are Hindi on the Hindi channel (`COVER_LANGUAGE=english` = as before).
- **Length test (TECH, off):** `TECH_LENGTH_TEST=30` makes one of each day's two Shorts about 35 seconds long and the other about a minute; they swap time slots daily. The log line "watch report" compares them. It needs the free YouTube Analytics API switched on once (see "Paid AI later", step 1; `WATCH_REPORT=0` = off).
- **Loop-friendly Shorts:** the first frame is the hook image (no fade from black) and the Short ends on its last image with the closing line, not a black card, so replays loop smoothly. The final shot echoes the first.
- **Learns from your stats:** when new ideas are generated, the AI sees your most and least viewed uploads (read-only YouTube access, 1 quota unit) and leans toward what your audience watches.
- **Right category:** every main-channel video uploads as *Entertainment*, every Discovery Mosti TECH video as *Science & Technology* (override with `YT_CATEGORY`).
- **No abstract filler when a few images are missing:** a missing shot is rebuilt from the nearest real image as a punch-in on another part of the frame with its own camera move (at most about a quarter of the shots); only beyond that does the quality check count filler.
- **Self-repairing storyboards:** an incomplete AI answer is repaired or asked for again instead of failing the run.
- **Screenplay first, then checked:** the AI writes a logline and a beat-by-beat screenplay before the shots, with captions that add to the picture instead of describing it. The result is checked in code (caption length, a caption on the hook, silent beats, repeated captions, shots that all look alike, running time); when rules are broken the AI rewrites the scenes once, and scene lengths are adjusted so the video fits its running time and every caption stays up long enough to read. The Actions log shows it as *screenplay check*.

## Watermark
Every video carries a semi-transparent **DiscoveryMosti** watermark (top-left on Shorts, clear of the Shorts buttons; bottom-right on films). Change it with the `WATERMARK` variable (empty = none). For YouTube's clickable *subscribe* watermark, also upload your logo in YouTube Studio → Customisation → Branding → Video watermark.

## Daily use
- **Every kind of story:** the main channel mixes romance (love stories), drama, suspense, comedy, sci-fi, horror (scary, never gory), mystery, thriller, adventure, fantasy, moral, motivational and emotional stories with explainers and facts; the genre at the start of each queue line sets the plot, the tone of the narration and the music. New ideas the AI adds never repeat a genre twice in a row.
- **A recurring series:** `series.json` holds the channel's own characters with a fixed look and voice (Jasoos Golgappa, a proud village detective, and Chameli, the goat who really solves the case). A queue line such as `comedy | @jasoos The case of ...` makes an episode with exactly those character designs; the AI adds new episodes when it refills the queue. A second series, *Guddu Ke Kisse*, tells relatable school-and-family comedy about a schoolboy whose small problems explode into chaos, in its own bold 2D cartoon look (a series or the `relatable` genre can set its own picture style). Add your own series to the file the same way.
- **Ideas refill themselves:** when `stories.txt` drops below 5 ideas (or `films.txt` below 2), the AI adds fresh original ones that don't repeat past videos. You can still **add your own** (`genre | idea`), editing on github.com works fine. Each upload removes the top line and logs the link in `done.txt`.
- **Royalty-free music that suits the story:** by default each video gets a recording from Kevin MacLeod's royalty-free library (incompetech.com), chosen by the story's kind and mood (playful for comedy, eerie for horror, soft for romance, driving for adventure), without singing, long enough not to loop, and never the same piece twice in a row on a channel (`music_used.txt`). It is free under Creative Commons Attribution 4.0, so the credit line is added to the video's description automatically; that credit is also what lets YouTube release a Content ID claim on this music. Its volume follows the scenes' cues. `MUSIC_SOURCE=score` switches to the composed score below.
- **A composed film score (fallback, or `MUSIC_SOURCE=score`):** the background music is composed for each video and follows its scenes like incidental music: every scene has a cue (calm, build, tension, peak, release), and strings, a plucked arpeggio, bass, a melody and light percussion come in and drop out with it, with a swell and a low hit at the peak. Key, tempo and chords come from the story's mood, and the melody differs from video to video. It stays under the narration. Original and synthesized, so there is no copyright risk.
- **Or your own tracks (BGM):** drop royalty-free tracks in `music/` (see `music/README.md`); they are used instead of the composed score and their volume follows the same cues. Each video gets one that fits its mood, cut to length, looped if it is short and levelled to the same loudness. A track that can't be read is skipped. Without any, a generated ambient pad is used.
- **Title + thumbnail checked together:** before upload, the title and the thumbnail text are checked as one pairing (title under 60 characters with the subject up front for phones, no shouting or vague hype words, thumbnail 2-4 words that add to the title instead of repeating it). If something is off, the AI rewrites them once. Rules adapted from [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) (MIT).
- **Free teaser Short from every weekly film:** right after the film is up, the same run cuts a 25-40 s vertical teaser from the film's own pictures (no new images): a new hook and new captions, the whole picture sharp over a blurred copy, original music, and a link to the full film. It appears in `done.txt` as `teaser` and never uses up a Short window.
- **Never misses, never doubles:** GitHub can delay or drop scheduled runs when it is busy (this repo has seen 3.5 h delays and skipped slots), so every publishing window gets 5-6 tries an hour apart. Each try first runs `scripts/due.py`, which reads `done.txt` in seconds: the first try that gets through makes the video, the others see it is up and stop. Exactly one video per window:

  | Channel | Window (audience's time) | In IST | Video | Tries |
  |---|---|---|---|---|
  | Entertainment (India) | 11:00 – 15:00 IST, daily | same | Short | 4, hourly |
  | Entertainment (India) | 18:00 – 22:00 IST, daily | same | Short | 4, hourly |
  | Entertainment (India) | Sunday 14:00 – 18:00 IST | same | weekly film | 4, hourly |
  | TECH (USA) | 11:00 – 15:00 US Eastern, daily | 21:30 – 01:30 (winter) | Short | hourly |
  | TECH (USA) | 18:00 – 22:00 US Eastern, daily | 04:30 – 08:30 (winter) | Short | hourly |
  | TECH (USA) | Saturday 14:00 – 18:00 US Eastern | Sunday 00:30 – 04:30 (winter) | weekly deep dive | hourly |

  Each window opens about an hour before that audience is most online (lunch break and evening), so the video is up when they start scrolling. US daylight saving is handled automatically; in summer the TECH times are one hour earlier in IST.

  A try that GitHub starts late still counts for the window it was planned for. In the Actions list these runs are called *"Automatic: uploads only if a video is due"*; most of them finish in seconds with nothing to do, which is normal.
- **Timer mode:** *Run workflow* with **only_if_due** ticked behaves like a timer tick: it uploads only if the current window's video isn't up yet (format and preview are then ignored), so any timer can press it safely. This repo uses Claude scheduled tasks as that punctual timer, because GitHub dropped every scheduled try on 29 Oct 2026. They send *Timer tick* to a small Claude session (*YouTube upload timer*), which presses the button in timer mode. **Those ticks must fall inside the windows above** (for the main channel: around 11:20 and 13:20 IST, 18:20 and 20:20 IST daily, and 14:30 IST on Sunday for the film); a tick outside a window does nothing. The second tick of each window is a backup that finds the video up and stops. Each tick uses under a cent of Claude usage (Haiku). Pause or delete them under *Scheduled tasks* in claude.ai; GitHub's own tries keep running either way.
- **Exact timing (optional, free):** if GitHub keeps skipping, let a free cron service trigger the tries instead. Create a fine-grained GitHub token (Settings → Developer settings → Fine-grained tokens → only this repo → *Contents: Read and write*), then on cron-job.org add a job every hour at :40 that sends `POST https://api.github.com/repos/discoverymosti/silent-stories/dispatches` with headers `Authorization: Bearer <token>`, `Accept: application/vnd.github+json` and body `{"event_type": "publish-tick"}`. The due check still guarantees one video per window.
- **Change windows:** edit `WINDOWS` in `scripts/due.py` (hours in the audience's own time zone, set by `TZ`) and the matching `cron` lines in `.github/workflows/publish.yml` / `publish-tech.yml` (cron times are UTC).

## Second channel: Discovery Mosti TECH
Silent tech Shorts (AI visuals, captions, original music, no voice), 2 a day, from the same repo and the same free AI keys:

**Weekly deep dive:** every Saturday the TECH channel makes one widescreen long video of about three minutes from `channels/tech/films.txt` (`deepdive | topic`): one technology explained properly (what it is, how it works step by step, where you already use it, what people get wrong, what comes next), narrated in your voice with subtitles. The AI adds topics when fewer than two are left.

**Spoken-word subtitles:** on the TECH channel the narration appears on screen two or three words at a time, in step with the voice; numbered items move to a yellow label near the top (`TECH_SUBTITLES=off` returns to short captions). **More formats:** `myths` (tech myths busted), `hacks` (three quick tricks) and `versus` (two technologies compared), next to explainer, tip, product, list and news.

**"repos" list videos:** a queue line `repos | Free open-source projects on GitHub that replace paid apps` makes a countdown of five or six real projects. Their names, descriptions and links are read from GitHub's public search at run time (never invented), a banner on top says what the video is, each item gets a yellow numbered label, the links go into the description, and `channels/tech/repos_used.txt` keeps a project from appearing twice.
- **What:** how technology works (`explainer`), practical phone/PC/app/AI tips (`tip`), what products do (`product`), and once a day a real tech news story (`news`) taken from the Hacker News front page, with the source linked in the description. Only headlines about technology itself are used (human-interest, politics and company-drama stories are skipped), and every TECH video is written as an explainer, never as an emotional story. Accuracy rules forbid invented numbers or quotes; visuals use generic devices only (no logos or real product photos).
- **Where:** its own queue `channels/tech/stories.txt`, upload log `channels/tech/done.txt` and YouTube connection `channels/tech/yt_token.enc`; workflow **Discovery Mosti TECH - Publish Short** (`publish-tech.yml`).
- **When (one Short per window):** 12:30–18:30 IST and 00:30–05:30 IST, daily (07–13 and 19–24 UTC). The Claude upload timer presses its button at 13:20 / 16:20 IST and 01:20 / 03:50 IST.
- **Safe:** a TECH upload is refused if the connected channel's name doesn't contain "TECH", so it can never land on DiscoveryMosti. Thumbnails use FLUX.2 [klein] 4B so both channels fit in Cloudflare's free daily allowance.
- **Connect it once:** Actions → **Connect YouTube channel** → *channel* = `tech` → Run (code empty) → open the link, **pick the Discovery Mosti TECH channel**, Allow → run again with *channel* = `tech` and the `localhost` address in *code*. The log must say `Connected channel: Discovery Mosti TECH`.

## Optional variables
| Variable | Default |
|---|---|
| `YT_PRIVACY` | `public` (`private` = upload for review, publish in YouTube Studio) |
| `GEMINI_MODEL` | auto (newest Gemini Flash) |
| `GEMINI_IMAGE_MODEL` | auto (newest Gemini image model) |
| `VISUAL_STYLE` | look of the Entertainment channel: `madhubani` (see [The living Madhubani painting](#the-living-madhubani-painting-entertainment)) |
| `FOLK_PAINT`, `FOLK_OPENING`, `FOLK_FRAME`, `RANGI_ON_FRAME` | `1` each: the parts of the living painting; `0` = off |
| `STYLE_TEST` | `0`; `poster` (or another look) = one of each day's two Entertainment Shorts uses that look, for comparing |
| `TECH_VISUAL_STYLE` | look of the TECH channel: `cartoon` |
| `VISUAL_MODE` | `ai` (original AI images) or `stock` (Pixabay/Pexels) |
| `CHANNEL_NAME` | `DiscoveryMosti` (shown on end card) |
| `CHANNEL_HASHTAG` | `#DiscoveryMosti` |
| `WATERMARK` | `DiscoveryMosti` |
| `YT_LANGUAGES` | silent video: `es,pt,hi,id,ar,fr,de,ja`; Hindi voice: `en` (Hinglish); English voice: none |
| `MAX_FALLBACK_SCENES` | `2` for Shorts, `4` for films: skip the upload if more scenes than this end up as plain gradient filler |

## Copyright-safe by design
- Visuals: original AI images (Gemini / Cloudflare FLUX / Pollinations), no stock or third-party clips unless AI fails.
- Quality gate: a video with too many filler scenes is not uploaded (protects monetisation from the low-effort/reused content policy).
- Music: synthesized in the pipeline (original), or your own royalty-free files in `music/`.
- AI disclosure: uploads set *altered or synthetic content* when AI visuals are used, as YouTube requires.
- Custom thumbnails need a phone-verified channel: youtube.com/verify

## Monthly cost: ₹0 / $0 with the current setup
| Service | Used for | Free allowance | This channel uses | Cost |
|---|---|---|---|---|
| GitHub Actions | rendering + uploading | unlimited minutes on a **public** repo | ~20 min/day + ~40 min/week | free |
| Gemini API (AI Studio, free tier) | storyboard, SEO title/description/tags | free-tier daily request limits | 1 request/video | free |
| Cloudflare Workers AI (FLUX) | AI images | 10,000 neurons/day (resets 00:00 UTC) | ~12 images/Short, ~22/film; Sunday has one Short + the film so the day stays inside the allowance | free |
| YouTube Data API | upload + thumbnail | 10,000 quota units/day | ~1,650 units/video | free |
| Google Cloud project (OAuth) | sign-in for uploads | free, no billing account needed | n/a | free |
| Music | original synthesized score | n/a | n/a | free |
| Meta Graph API | Instagram Reels + Facebook Page | free (rate limits: 50 IG posts/day) | 1-2 posts/day | free |
| X API (Free tier) | posts with the YouTube link | free write tier (check developer.x.com for the current monthly post cap) | ~2 posts/day | free |

### Free AI backups (optional, all free tiers, no card)
If the main provider is busy or out of free quota, the next one takes over automatically. Add any of these as repository secrets; leave out the ones you don't want.

| Secret | Used for | Where to get it (free) |
|---|---|---|
| `GROQ_API_KEY` | story text backup (fast GPT-OSS 120B / Qwen) | console.groq.com → API Keys |
| `OPENROUTER_API_KEY` | story text (only `:free` models) | openrouter.ai → Keys |
| `OLLAMA_API_KEY` | story text backup (Ollama's hosted open models: GPT-OSS, Qwen, DeepSeek; the best ones the account offers are picked automatically) | ollama.com → sign in → Settings → Keys |
| `HF_TOKEN` | images (FLUX, small monthly free credits) | huggingface.co → Settings → Access Tokens (Read) |
| `TOGETHER_API_KEY` | images (`FLUX.1-schnell-Free`) | api.together.ai → API Keys |
| `POLLINATIONS_TOKEN` | images and text (daily free allowance; without a token only ~1 image) | pollinations.ai → sign in → API token |
| `AI_HORDE_KEY` | images: queue priority on AI Horde's free community GPUs (works without a key too) | aihorde.net → Register (free) |

Built in, no signup: **Pollinations** text and images, and **Cloudflare text models** (reuse your Cloudflare key, last resort because they share the image allowance). Gemini tries the newest Flash models (the smartest free ones), then Flash-Lite and Gemma 4, each with its own free quota; Gemini 3.1 Pro and Gemini 4 are paid-only, so they are never called.

Order: text = Gemini → Groq → OpenRouter → Ollama → Pollinations → Cloudflare; images = Cloudflare **FLUX.2 [klein] 4B** (true 9:16 / 16:9 frames; FLUX.1 [schnell] if klein refuses a prompt; the thumbnail, which decides clicks, gets the bigger **FLUX.2 [klein] 9B** - about 1,360 of the 10,000 free daily neurons, versus ~100-160 per 4B scene) → Hugging Face → Together → Pollinations → **AI Horde** (free volunteer GPUs, no signup; every image still missing is sent at once and they run in parallel, Z-Image-Turbo / FLUX.1-schnell / SDXL, commercial-use licences only) → (stock footage if `PIXABAY_API_KEY`/`PEXELS_API_KEY`). Run **Actions → Check free AI providers** to see which ones work.

**Free models only, until the channel earns.** The only paths here that can bill are Claude (writing) and Gemini pictures, and both stay off until the [paid tier](#paid-ai-later-switches-on-by-itself-once-the-channel-earns) switches on, which also needs a paid key or billing that only you can add. Cloudflare's free plan simply stops for the day at its limit (the video waits for tomorrow, nothing is charged), and GitHub, YouTube and Google sign-in are free.

**What would cost money (only if you turn it on):** the paid AI tier below, Cloudflare Workers Paid ($5/month, only if you want more than ~10k neurons/day, e.g. more videos per day), or making the repo **private** (GitHub Free includes 2,000 Actions minutes/month, enough for this; beyond that ~$0.008/min). Never add a payment method you don't intend to use.

### Paid AI later: switches on by itself once the channel earns
`AI_TIER=auto` (the default) keeps every run on the free models. At the start of each run it reads the channel's YouTube earnings for the last 28 days (read-only), and only when they reach `PAID_MIN_REVENUE_USD` (default **20**) does it use the paid models below, the free ones staying as backup. If earnings drop, it goes back to free by itself. Paid use is capped at `PAID_BUDGET_USD` per calendar month (default **85**) and at `PAID_CREDIT_USD` in total over all months (default **165**, the size of a promotional API credit: once it is used, runs are free again for good). While paid, Claude does every text step, not only the stories (`PAID_HEAVY=0` limits it to stories); paid pictures stay under $10 a month: each paid call's estimated cost is written to `spend.txt`, and at the cap the run continues on the free models until the next month. Earnings are never printed or saved, because the Actions logs of a public repository are public.

| Paid model | Does | Needs (only you can add it) | Approx. cost |
|---|---|---|---|
| Claude Opus 5.5 | writes the ideas and stories (translations stay free) | `ANTHROPIC_API_KEY` secret with credit | ≈ $0.15–0.30 per video |
| Gemini image model | draws the scene pictures and the thumbnail | billing on the Google Cloud project of `GEMINI_API_KEY` | ≈ $0.04–0.07 per picture (≈ $0.50–0.80 per Short) |

When the channel is monetized:
1. Google Cloud console (the project of your YouTube OAuth client) → APIs & Services → Library → enable **YouTube Analytics API**.
2. Actions → **Connect YouTube channel**, twice as in step 2. The sign-in now also asks to *view monetary YouTube Analytics reports*: allow it.
3. Add the `ANTHROPIC_API_KEY` secret, and set a monthly spend limit in the Anthropic Console as a second guard. Optional: enable billing for Gemini pictures, with a Google Cloud budget alert.
4. Run **Actions → Check free AI providers**: the first row shows `AI tier PAID` or why it is still free.

Variables (Settings → Secrets and variables → Actions → **Variables**): `AI_TIER` = `free` (never pay) / `auto` / `paid` (paid models now, within the budget); `PAID_MIN_REVENUE_USD`; `PAID_BUDGET_USD`; `CLAUDE_MODEL` (default `claude-opus-5-5`; `claude-fable-5-1` is Anthropic's most capable model, about 2.5× the price). `FREE_ONLY=true` is an emergency switch that forces free whatever else is set.

## Good to know
- **Unverified API project:** YouTube may lock API uploads to *private* until your Google Cloud project passes the [YouTube API audit](https://support.google.com/youtube/contact/yt_api_form). Until then, flip each video to public in YouTube Studio (one click), or submit the audit form.
- **Quota:** 10,000 units/day; one upload = 1,600, so up to 6/day.
- **Reused content policy:** YouTube demonetises low-effort mass-produced content. Keep ideas original, check previews, and mix in some hand-made Shorts. Monetisation needs 1,000 subs + 10M Shorts views in 90 days.
- **Footage credit:** Pixabay and Pexels licences allow commercial use without attribution; the description still says "Footage: Pixabay/Pexels".
- **Cross-posting:** the same `short.mp4` works on Instagram Reels and TikTok. Download it from Artifacts.
