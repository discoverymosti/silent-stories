"""
An original film score, composed in code for one video (no samples, no third-party music).

The score follows the story like incidental music does: every scene carries a cue (calm, build,
tension, peak, release) and the instruments come in and drop out with it. Strings hold the chords
all the way through; a plucked arpeggio, a bass, a melody and light percussion join as the cue
rises; a swell and a low hit mark the peak; everything thins out again for the release.

How the music is used, as an editor would use it:
- it is not wall to wall: a "silence" cue takes the music right down, so the moment after it lands harder;
- it is cut to the picture: a soft accent falls on a scene change where the story steps up, and the hit
  of the peak lands exactly on its scene;
- it ends, it does not just fade: the last bar comes home to the key's own chord and rings out.

    compose(mood, seconds, cues, dest_wav, seed)

mood: warm | sad | tense | curious | uplifting (key, tempo and chords).
cues: [(start_second, cue_word), ...] in video time, one per scene.
Pure numpy; pipeline.py adds the room reverb and levels with ffmpeg.
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100
# key (MIDI note of the scale's root), tempo, scale and one chord per bar (scale degrees, 0 = the root)
MOODS = {
    "warm":      {"root": 60, "bpm": 84,  "scale": (0, 2, 4, 5, 7, 9, 11), "chords": (0, 4, 5, 3, 0, 4, 3, 4)},
    "sad":       {"root": 57, "bpm": 66,  "scale": (0, 2, 3, 5, 7, 8, 10), "chords": (0, 5, 2, 6, 0, 5, 3, 4)},
    "tense":     {"root": 50, "bpm": 100, "scale": (0, 2, 3, 5, 7, 8, 10), "chords": (0, 0, 5, 4, 0, 0, 3, 4)},
    "curious":   {"root": 53, "bpm": 96,  "scale": (0, 2, 4, 6, 7, 9, 11), "chords": (0, 1, 0, 4, 5, 1, 0, 4)},
    "uplifting": {"root": 55, "bpm": 108, "scale": (0, 2, 4, 5, 7, 9, 11), "chords": (3, 0, 4, 5, 3, 0, 4, 4)},
}
CUE_LEVEL = {"calm": 1.0, "build": 2.0, "tension": 3.0, "peak": 4.0, "release": 1.3, "silence": 0.0}


def _hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def _degree(m: dict, degree: int, octave: int = 0) -> int:
    """MIDI note of a scale degree (degrees past 6 continue into the next octave)."""
    scale = m["scale"]
    return m["root"] + 12 * (octave + degree // 7) + scale[degree % 7]


def _env(n: int, attack: float, release: float) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a, r = min(n // 2, int(attack * SR)), min(n // 2, int(release * SR))
    if a > 1:
        e[:a] = np.linspace(0, 1, a) ** 2
    if r > 1:
        e[-r:] *= np.linspace(1, 0, r) ** 2
    return e


def _strings(freq: float, dur: float) -> np.ndarray:
    """A soft sustained string section: two slightly detuned voices, slow in, slow out."""
    n = int((dur + 0.9) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    out = np.zeros(n, dtype=np.float32)
    for detune in (0.997, 1.004):
        for k in range(1, 7):
            out += np.sin(2 * np.pi * freq * detune * k * t + k) / (k ** 1.6)
    vibrato = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
    return out * vibrato * _env(n, 0.7, 0.9) * 0.18


def _pluck(freq: float, dur: float, bright: float = 1.0) -> np.ndarray:
    """A plucked or struck note (harp, piano, celesta): the high partials die away first."""
    n = int(max(dur, 0.25) * SR + 0.6 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    out = np.zeros(n, dtype=np.float32)
    for k in range(1, 9):
        out += np.sin(2 * np.pi * freq * k * t) * np.exp(-t * (1.6 + 1.1 * k / bright)) / (k ** 1.25)
    out[:220] *= np.linspace(0, 1, 220)
    return out * 0.5


def _bass(freq: float, dur: float) -> np.ndarray:
    n = int(dur * SR + 0.2 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    out = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t)) * np.exp(-t * 2.2)
    out[:300] *= np.linspace(0, 1, 300)
    return out.astype(np.float32) * 0.55


def _kick() -> np.ndarray:
    t = np.arange(int(0.35 * SR), dtype=np.float32) / SR
    phase = 2 * np.pi * (45 * t + (110 - 45) / 14 * (1 - np.exp(-14 * t)))
    return (np.sin(phase) * np.exp(-t * 16)).astype(np.float32) * 0.8


def _shaker(rng: np.random.Generator) -> np.ndarray:
    n = int(0.09 * SR)
    noise = np.diff(rng.standard_normal(n + 1)).astype(np.float32)  # high-passed noise
    return noise * np.exp(-np.arange(n) / SR * 45) * 0.10


def _swell(dur: float, rng: np.random.Generator) -> np.ndarray:
    """A rising wash of noise into a big moment."""
    n = int(dur * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    smooth = np.cumsum(noise)
    smooth = (smooth[40:] - smooth[:-40]) / 40  # gentle low-pass
    ramp = np.linspace(0, 1, len(smooth)) ** 2.5
    return smooth * ramp * 0.5


def _hit() -> np.ndarray:
    t = np.arange(int(1.6 * SR), dtype=np.float32) / SR
    return ((np.sin(2 * np.pi * 52 * t) + 0.5 * np.sin(2 * np.pi * 78 * t)) * np.exp(-t * 2.6)).astype(np.float32) * 0.7


def _add(mix: np.ndarray, sound: np.ndarray, at: float, gain: float, pan: float = 0.5) -> None:
    """Place a sound in the stereo mix (pan 0 = left, 1 = right)."""
    i = int(at * SR)
    if i >= mix.shape[1] or gain <= 0:
        return
    n = min(len(sound), mix.shape[1] - i)
    mix[0, i:i + n] += sound[:n] * gain * np.cos(pan * np.pi / 2)
    mix[1, i:i + n] += sound[:n] * gain * np.sin(pan * np.pi / 2)


def cue_levels(cues: list[tuple[float, str]], seconds: float) -> list[tuple[float, float]]:
    """(time, level 0-4) per scene. Without usable cues: the classic arc of a short story, calm at the
    start, building to a peak about three quarters in, then a release."""
    known = [(max(0.0, float(t)), CUE_LEVEL[str(c).strip().lower()]) for t, c in cues or []
             if str(c).strip().lower() in CUE_LEVEL]
    if len(known) >= max(2, len(cues or []) // 2):
        return sorted(known)
    times = [float(t) for t, _ in cues] if cues else [seconds * k / 8 for k in range(8)]
    arc = []
    for t in times:
        x = t / max(seconds, 1.0)
        arc.append((t, 1.0 if x < 0.2 else 2.0 if x < 0.5 else 3.0 if x < 0.68 else 4.0 if x < 0.85 else 1.3))
    return arc


def compose(mood: str, seconds: float, cues: list[tuple[float, str]], dest: Path, seed: int = 1) -> None:
    m = MOODS.get(mood, MOODS["warm"])
    rng = np.random.default_rng(seed)
    beat = 60.0 / m["bpm"]
    bar = 4 * beat
    bars = int(np.ceil(seconds / bar)) + 1
    mix = np.zeros((2, int((seconds + 3) * SR)), dtype=np.float32)
    levels = cue_levels(cues, seconds)

    def level(t: float) -> float:  # the cue level at a moment, eased over about a second
        now = [lv for at, lv in levels if at <= t]
        ahead = [(at, lv) for at, lv in levels if at > t]
        cur = now[-1] if now else levels[0][1]
        if ahead and ahead[0][0] - t < 1.0:
            cur += (ahead[0][1] - cur) * (1 - (ahead[0][0] - t))
        return cur

    # a two-bar melodic idea, repeated over the changing chords so the score has a theme
    steps = (0, 2, 4, 2, 1, 4, 7, 3)
    motif = [[(b, 1.0, int(rng.choice(steps[:4]))) for b in (0, 1.5, 2.5)] + [(3.5, 0.5, int(rng.choice(steps)))],
             [(b, 1.0, int(rng.choice(steps))) for b in (0, 1, 2)] + [(3, 1.0, 0)]]
    kick = _kick()

    last_bar = max(0, int(seconds / bar) - 1)
    for b in range(bars):
        t0 = b * bar
        chord = m["chords"][b % len(m["chords"])]
        lv = level(t0)
        if b >= last_bar:  # the ending: home to the key's own chord, no drums, and let it ring
            chord, lv = 0, min(lv, 1.3)
        triad = [_degree(m, chord + k) for k in (0, 2, 4)]
        # strings: the bed under everything, a little fuller as the story rises
        for n, note in enumerate(triad):
            _add(mix, _strings(_hz(note - 12 if n == 0 else note), bar), t0,
                 (0.30 + 0.07 * lv) * min(1.0, 0.12 + lv), 0.35 + 0.15 * n)  # almost nothing under a "silence" cue
        if lv >= 3.5:  # an octave doubling at the peak
            _add(mix, _strings(_hz(triad[2] + 12), bar), t0, 0.22, 0.6)
        # arpeggio: quarter notes when calm, eighths once the story builds
        if lv >= 0.9:
            count = 8 if lv >= 2 else 4
            order = (0, 1, 2, 1, 0, 2, 1, 2)
            for k in range(count):
                at = t0 + k * (bar / count)
                note = triad[order[k % 8]] + 12
                _add(mix, _pluck(_hz(note), bar / count, 1.0 + 0.2 * lv), at, 0.16 + 0.04 * level(at), 0.68)
        # bass: on the bar when building, on every half bar under tension
        if lv >= 1.6:
            for k in range(2 if lv >= 2.8 else 1):
                _add(mix, _bass(_hz(triad[0] - 24), bar / 2), t0 + k * bar / 2, 0.42 + 0.06 * lv, 0.5)
        # melody: the theme, from "build" upwards
        if lv >= 1.9:
            for beat_at, length, step in motif[b % 2]:
                at = t0 + beat_at * beat
                _add(mix, _pluck(_hz(_degree(m, chord + step, 1)), length * beat, 1.6), at, 0.30 + 0.05 * level(at), 0.32)
        # percussion: only for tension and the peak
        if lv >= 2.8:
            for k in (0, 2):
                _add(mix, kick, t0 + k * beat, 0.30 + 0.08 * (lv - 2.8), 0.5)
            for k in range(8):
                _add(mix, _shaker(rng), t0 + k * beat / 2, 0.5 if k % 2 else 0.3, 0.75)

    # a "silence" cue really is one: the whole score drops away for that scene (the bars above only change
    # instruments bar by bar, which is too slow for a held breath)
    ends = [at for at, _ in levels[1:]] + [seconds]
    gain = np.ones(mix.shape[1], dtype=np.float32)
    ramp = int(0.3 * SR)
    for (at, lv), end in zip(levels, ends):
        if lv < 0.5:
            a, b = int(at * SR), min(int(end * SR), mix.shape[1])
            gain[a:b] = 0.08
            gain[max(0, a - ramp):a] = np.minimum(gain[max(0, a - ramp):a], np.linspace(1, 0.08, a - max(0, a - ramp)))
            if b + ramp <= mix.shape[1]:
                gain[b:b + ramp] = np.linspace(0.08, 1, ramp)
    mix *= gain
    # cut to the picture: a swell into every peak and a low hit as it lands (after a silence, the hit
    # alone: the quiet is the build-up); a soft accent (the chord, plucked low) on a scene change where
    # the story steps up
    previous = levels[0][1]
    for at, lv in levels:
        if lv >= 3.9 > previous and at > 2.0:
            if previous >= 0.5:
                _add(mix, _swell(1.8, rng), at - 1.8, 0.5, 0.5)
            _add(mix, _hit(), at, 0.6, 0.5)
        elif lv > previous + 0.5 and at > 1.0 and at < seconds - 2:
            chord = m["chords"][int(at / bar) % len(m["chords"])]
            for k in (0, 2, 4):
                _add(mix, _pluck(_hz(_degree(m, chord + k) - 12), 1.2, 0.8), at, 0.22, 0.5)
        previous = lv
    # the last note: the key's own chord, plucked, ringing into the fade
    end = max(0.0, seconds - 2.6)
    for n, k in enumerate((0, 2, 4, 7)):
        _add(mix, _pluck(_hz(_degree(m, k)), 2.4, 1.2), end + 0.06 * n, 0.24, 0.5)

    mix = mix[:, :int(seconds * SR)]
    mix = np.tanh(mix * 1.1)  # gentle limiter
    peak = float(np.abs(mix).max()) or 1.0
    pcm = (mix / peak * 0.85 * 32767).astype("<i2").T.tobytes()
    with wave.open(str(dest), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(pcm)
