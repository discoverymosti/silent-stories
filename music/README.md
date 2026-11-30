# Music (BGM)

Without any tracks here, every video gets a royalty-free recording that suits its story, picked automatically
from Kevin MacLeod's library at incompetech.com (Creative Commons Attribution 4.0; the credit goes into the
video description). If that library can't be reached, or with `MUSIC_SOURCE=score`, the video gets an
original score composed for it in code (`scripts/score.py`):
strings, a plucked arpeggio, bass, a melody and light percussion that follow each scene's cue (calm, build,
tension, peak, release).

Drop royalty-free tracks here to use real recordings instead. Their volume follows the same cues: softer
under calm scenes, full at the peak.
Formats: mp3, m4a, aac, wav, ogg, opus, flac.

- `music/<mood>/`: used for that mood (`warm`, `sad`, `tense`, `curious`, `uplifting`)
- `music/`: used for any mood that has no folder of its own

What happens to a track: one is picked at random, silence at its start is skipped, it is cut to the
video's length (looped if shorter, started at a random point if much longer), levelled to the same
loudness as every other upload and faded in and out. Cover art inside the file is ignored. A file
that can't be read is skipped; the run's log names the track used (`'music': ...`).

Safe sources: YouTube Studio → Audio Library (filter "Attribution not required"), Pixabay Music.
Do not use copyrighted songs. Shorts with claimed music can be blocked or demonetised.
