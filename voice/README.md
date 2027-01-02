# Your voice

Every video is narrated in **your own voice**. You provide one clip, once; AI then speaks each video's
narration in that voice (the free, open-source Chatterbox model, run on GitHub's computer: no paid service,
and the clip is not sent to any other service).

## Add your voice sample (once)
1. Record **15-30 seconds** of yourself talking naturally, the way you would tell a story.
   Quiet room, no music, phone a hand's width from your mouth. Any phone voice recorder works.
2. Upload it **into this folder** named `sample` + its ending, e.g. `voice/sample.mp3`, `sample.m4a` or
   `sample.wav` (github.com: open this folder → *Add file* → *Upload files*).
3. Run the **Test my cloned voice** workflow (Actions tab; *language*: Hindi = Entertainment, English = Tech)
   and download `my-cloned-voice` from the run's Artifacts (kept for 7 days) to hear it.
   Not happy? Replace the sample with a cleaner or livelier one and test again.

Until a sample is here, no video is published (never a silent one). Only ever use your own voice.

Privacy: if this repository is public, anyone can download the sample. Your narrated videos are
public too, but a clean sample is easier to misuse. A private repository avoids that, but then GitHub's
minutes cost money (see *Monthly cost* in the main README).

## Character voices: one voice, many characters
On the Entertainment channel the characters of a story speak some lines themselves: 2-3 short ones in a Short,
10-14 in a film. It is still your own cloned voice, acted a little livelier and moved only slightly higher or
lower for the kind of character (a touch higher for a child, a touch lower for an old man), so it is clearly
still you. The voice test speaks one line for each kind: man, woman, boy, girl, old man, old woman, creature, giant.

The repository variable `CHARACTER_VOICES` changes this:
- `own` (default): as described.
- `stock`: characters speak in the voice model's own stock voice, tuned in pitch for each kind; you stay the
  narrator. Nobody's voice is cloned. The voice test does not play these voices.
- `off`: no character lines, the narrator tells everything.

To give a character a voice of your choice, put a 15-30 second clip in `voice/characters/` named after
the kind, e.g. `voice/characters/woman.mp3` or `old_man.mp3`. It is then used with `own` and with `stock`.
Only use clips of people who agreed to it (yourself acting a voice works well).

## Speaking pace
`pace.txt` in this folder is written by the pipeline: the words per second your cloned voice really speaks,
measured on each narrated video (Tech: `channels/tech/voice/pace.txt`). The next script is written with as many
words as fit the planned length at that pace. You never need to edit it; delete it to start measuring afresh.

## Settings (repository variables)
- `NARRATION`: `clone` (default, as above) · `record` (you record every video yourself: the pipeline
  writes `voice/<story>/script.md`, for Tech in `channels/tech/voice/`; you upload your recording into that
  folder, and the video is built around it) · `optional` (like record, silent when there is no recording) ·
  `off` (silent videos).
- Language: the Entertainment channel is narrated in **Hindi**, the Tech channel in **English**.
  Change them with `NARRATION_LANGUAGE` and `TECH_NARRATION_LANGUAGE`; 23 languages work.
  One sample serves both: the model keeps your voice across languages.
- How lively the voice speaks: `VOICE_CFG`, `VOICE_EXAGGERATION`, `VOICE_TEMPERATURE`. Change one, then listen
  with the voice test before the next video uses it.
- Checks and repairs: `VOICE_LENGTH_CHECK`, `VOICE_PITCH_TAKES`, `KEEP_VOICE`; the fixed version of the voice
  model: `VOICE_MODEL_REV`. All of them are explained in the table *Voice and sound* in the main README.
- The Tech channel uses the same sample; a different one can go in `channels/tech/voice/sample.*`
  (the voice test always uses the one in this folder). `TECH_NARRATOR_VOICE=stock` = the model's American voice.
