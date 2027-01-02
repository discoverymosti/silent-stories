"""
Speak narration lines in the channel owner's own voice, cloned from one sample clip they provided.

Uses Chatterbox (Resemble AI, MIT licence), which runs on the free GitHub runner's CPU: no paid
service, and the sample never leaves the runner. Only ever use a sample of your OWN voice.

  python scripts/clone_voice.py SAMPLE.wav LINES.json OUT_DIR [language]

LINES.json is a list; line N is written to OUT_DIR/line_NN.wav (empty lines are skipped). An item is
the text to speak in the owner's voice, or {"text", "file", "voice", "ref", "own"} for a CHARACTER
line (any "voice" other than "narrator"): with "own" it is spoken in the owner's own cloned voice, acted
a little livelier; otherwise in the model's built-in stock voice; a clip "ref" the owner provided for
that character is used when there is one. The pitch of every
take is written to OUT_DIR/pitch.json, so the pipeline can tune character voices.
Called by pipeline.py; needs requirements-voice.txt.
"""
from __future__ import annotations

import json
import os
import sys
import time
import wave
from pathlib import Path

LANGS = {"arabic": "ar", "danish": "da", "german": "de", "greek": "el", "english": "en", "spanish": "es",
         "finnish": "fi", "french": "fr", "hebrew": "he", "hindi": "hi", "italian": "it", "japanese": "ja",
         "korean": "ko", "malay": "ms", "dutch": "nl", "norwegian": "no", "polish": "pl", "portuguese": "pt",
         "russian": "ru", "swedish": "sv", "swahili": "sw", "turkish": "tr", "chinese": "zh"}
WORDS_PER_SECOND = 2.4


def tail_cut(y, sr: int, expected: float, over: tuple = (1.2, 0.3), after: float = 0.85, dip_ok: bool = True) -> int:
    """Where a short acted line really ends. The voice model sometimes keeps going after the last word of
    a short line (a breath, a hum, a burst of noise). If the take runs clearly longer than the words need:
    1. it is cut at the first pause that comes once the words should be over; or, with no pause,
    2. at the deepest dip in loudness around the time the words should end, when what follows is clearly
       quieter than the speech (the usual shape of a breath or hiss stuck onto the last word).
    Returns the number of samples to keep (all of them when the take is fine or no such point exists)."""
    import numpy as np
    n = len(y)
    if n / sr <= over[0] * expected + over[1]:  # not clearly longer than the words need: leave it alone
        return n
    hop = int(sr * 0.02)
    frames = n // hop
    rms = np.sqrt(np.mean(np.asarray(y[:frames * hop], dtype="float32").reshape(frames, hop) ** 2, axis=1))
    rms = np.convolve(rms, np.ones(3) / 3, mode="same")  # 60 ms smoothing
    peak = float(rms.max())
    quiet = rms < max(peak * 0.12, 1e-4)
    first, need, run = int(after * expected / 0.02), 9, 0  # a pause of 0.18 s or more, once the words should be over
    for i in range(frames):
        run = run + 1 if quiet[i] else 0
        if run >= need and i - run + 1 >= first:
            return min(n, (i - run + 1) * hop + int(sr * 0.04))  # a short tail so the word isn't clipped
    last = min(frames - 5, int(1.3 * expected / 0.02))
    if dip_ok and last > first:
        speech = float(np.median(rms[rms > peak * 0.12]))
        dip = first + int(np.argmin(rms[first:last]))
        if rms[dip] < 0.4 * speech and float(np.mean(rms[dip:])) < 0.6 * speech:
            return min(n, dip * hop + int(sr * 0.02))
    return n


def voiced_end(y, sr: int) -> int:
    """Where the voice itself stops. Speech is mostly voiced (it has a pitch); a breath, a hiss or a burst
    of noise after the last word has none. Returns the number of samples up to the last voiced moment plus
    a short allowance for a final consonant, so whatever unvoiced sound trails after the speech is dropped,
    however long or loud it is. All samples are kept when no voice is found at all."""
    import numpy as np
    y = np.asarray(y, dtype="float32")
    win, hop = int(sr * 0.04), int(sr * 0.01)
    if len(y) < 2 * win:
        return len(y)
    lo, hi = int(sr / 400), int(sr / 70)  # pitch between 70 and 400 Hz
    peak = float(np.sqrt(np.mean(y ** 2)) + 1e-9)
    last = -1
    for start in range(len(y) - win, -1, -hop):  # from the end backwards: stop at the first voiced frame
        frame = y[start:start + win]
        energy = float(np.dot(frame, frame))
        if energy / win < (0.25 * peak) ** 2:
            continue  # too quiet to be a word
        frame = frame - frame.mean()
        ac = np.correlate(frame, frame, mode="full")[win - 1:]
        if ac[0] > 0 and float(ac[lo:hi].max()) / float(ac[0]) > 0.55:
            last = start + win
            break
    return len(y) if last < 0 else min(len(y), last + int(sr * 0.12))


def fade_out(wav, sr: int, seconds: float = 0.06):
    """A short fade at the very end, so a take never stops with a click."""
    import torch
    k = min(wav.numel(), int(sr * seconds))
    if k > 1:
        wav = wav.clone()
        wav[-k:] *= torch.linspace(1.0, 0.0, k)
    return wav


def _frames(y, sr: int):
    """Per 50 ms frame: how flat the spectrum is between 300 Hz and 8 kHz (speech: near 0, noise: high)
    and how loud the frame is against the whole take."""
    import numpy as np
    y = np.asarray(y, dtype="float32")
    hop = int(sr * 0.05)
    peak = float(np.sqrt(np.mean(y ** 2)) + 1e-9)  # the take's own loudness
    freqs = np.fft.rfftfreq(hop, 1 / sr)
    band = (freqs > 300) & (freqs < min(8000, sr / 2 - 200))
    window, flat, loud = np.hanning(hop), [], []
    for i in range(0, len(y) - hop, hop):
        seg = y[i:i + hop]
        spec = np.abs(np.fft.rfft(seg * window))[band] ** 2 + 1e-12
        flat.append(float(np.exp(np.mean(np.log(spec))) / np.mean(spec)))
        loud.append(float(np.sqrt(np.mean(seg ** 2))) / peak)
    return np.array(flat), np.array(loud)


def noise_burst(y, sr: int) -> float:
    """Seconds of noise inside a take. The voice model now and then drops noise into a line, in two shapes:
    1. static: a loud burst with a nearly flat spectrum (speech has pitch and gaps in its spectrum);
    2. a rough, crackling or garbled stretch: still voice-like, but every frame is far noisier than clean
       speech, for half a second on end (in clean speech only single frames, an "s" or "sh", are).
    A burst is half a second in which most frames are noisy."""
    import numpy as np
    if len(y) < int(sr * 0.05) * 12:
        return 0.0
    flat, loud = _frames(y, sr)
    total = 0.0
    for noisy, need in (((flat > 0.22) & (loud > 0.35), 7), ((flat > 0.03) & (loud > 0.25), 8)):
        noisy = noisy.astype(float)
        runs = np.convolve(noisy, np.ones(10), mode="valid")  # noisy frames in every half second
        if len(runs) and runs.max() >= need:
            total = max(total, float(noisy.sum() * 0.05))
    return total


def noise_tail(y, sr: int) -> int:
    """Where to cut a take whose END is noise: the voice model sometimes goes on after the last word with a
    rough or garbled sound that still has pitch (so voiced_end keeps it). If, from some pause on, hardly any
    clean speech follows but noisy frames do, everything from that pause is dropped. Returns the number of
    samples to keep (all of them when the ending is clean)."""
    import numpy as np
    hop = int(sr * 0.05)
    if len(y) < hop * 20:
        return len(y)
    flat, loud = _frames(y, sr)
    n = len(flat)
    clean, noisy, quiet = (flat < 0.02) & (loud > 0.25), (flat > 0.03) & (loud > 0.25), loud < 0.12
    for i in range(int(n * 0.4), n - 6):  # the earliest pause after which the rest is noise, not speech
        if quiet[i] and quiet[i - 1] and noisy[i:].sum() >= 6 and clean[i:].sum() <= 0.2 * (loud[i:] > 0.25).sum():
            return min(len(y), i * hop)
    return len(y)


# The voice model is fetched from its maker's page. VOICE_MODEL_REV pins one exact version of it, so the voice
# stays the same from video to video and a change on that page cannot break or alter it ("main" = always the
# newest, the earlier behaviour).
VOICE_MODEL_REV = (os.environ.get("VOICE_MODEL_REV") or "5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18").strip()
MODEL_FILES = {"ChatterboxTTS": ["ve.safetensors", "t3_cfg.safetensors", "s3gen.safetensors", "tokenizer.json", "conds.pt"],
               "ChatterboxMultilingualTTS": ["ve.pt", "t3_mtl23ls_v2.safetensors", "s3gen.pt",
                                             "grapheme_mtl_merged_expanded_v1.json", "conds.pt", "Cangjie5_TC.json"]}


def load_model(cls):
    """The voice model: the pinned version first; if that cannot be loaded, the newest one; and if that is
    incomplete too (a download that did not finish), the newest complete copy saved by earlier runs."""
    if VOICE_MODEL_REV and VOICE_MODEL_REV != "main":
        try:
            from huggingface_hub import snapshot_download
            d = snapshot_download(repo_id="ResembleAI/chatterbox", repo_type="model", revision=VOICE_MODEL_REV,
                                  allow_patterns=MODEL_FILES[cls.__name__], token=os.getenv("HF_TOKEN"))
            model = cls.from_local(Path(d), "cpu")
            print(f"  voice model: fixed version {VOICE_MODEL_REV[:12]}")
            return model
        except Exception as e:  # noqa: BLE001 - a pin that stopped working must never stop the video
            print(f"  voice model: the fixed version {VOICE_MODEL_REV[:12]} is not usable "
                  f"({type(e).__name__}: {str(e)[-90:]}); trying the newest")
    try:
        model = cls.from_pretrained(device="cpu")  # the string: the package compares it to "cpu"
        print("  voice model: the newest version (not pinned)")
        return model
    except Exception as first:  # noqa: BLE001 - any failure here: the saved copies are tried before giving up
        print(f"  voice model: the fresh copy is not usable ({type(first).__name__}: {str(first)[-90:]}); trying saved copies")
        saved = Path.home() / ".cache/huggingface/hub/models--ResembleAI--chatterbox/snapshots"
        for d in sorted((x for x in saved.glob("*") if x.is_dir()), key=lambda x: -x.stat().st_mtime):
            try:
                model = cls.from_local(d, "cpu")
            except Exception:  # noqa: BLE001
                continue
            print(f"  voice model: using the saved copy {d.name[:12]}")
            return model
        raise first


def main() -> int:
    # the workflow passes HF_TOKEN even when that secret is not set: an empty token makes the model
    # download send an invalid "Bearer " header and fail. The model is public; no token is needed.
    for var in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN"):
        if not os.environ.get(var, "").strip():
            os.environ.pop(var, None)
    sample, lines_file, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    language = (sys.argv[4] if len(sys.argv) > 4 else "English").strip().lower()
    code = LANGS.get(language, language if language in LANGS.values() else "")
    if not code:
        sys.exit(f"Voice cloning does not support the language {language!r}. Supported: {', '.join(sorted(LANGS))}.")
    lines = json.loads(lines_file.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)

    # how the voice is spoken (repository variables, so they can be tuned by ear without a code change):
    #   VOICE_CFG          0-1, higher keeps closer to the sample's own way of speaking
    #   VOICE_EXAGGERATION 0.25-1, higher is more expressive but less steady
    #   VOICE_TEMPERATURE  lower is steadier and more even, higher more lively
    # The defaults are the "4-more-expressive" setting the owner picked by ear in the voice test
    # (the model's own defaults are 0.5 / 0.5 / 0.8).
    def setting(name: str, default: float) -> float:
        try:
            return float(os.environ.get(name) or default)
        except ValueError:
            return default
    cfg, exaggeration, temperature = (setting("VOICE_CFG", 0.3), setting("VOICE_EXAGGERATION", 0.75),
                                      setting("VOICE_TEMPERATURE", 0.9))
    print(f"  voice settings: cfg {cfg}, exaggeration {exaggeration}, temperature {temperature}")

    import torch
    torch.manual_seed(7)  # the same voice colour from video to video
    t0 = time.time()
    if code == "en":
        from chatterbox.tts import ChatterboxTTS
        model = load_model(ChatterboxTTS)
        speak = lambda text: model.generate(text, exaggeration=exaggeration, cfg_weight=cfg,  # noqa: E731
                                            temperature=temperature)
    else:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        model = load_model(ChatterboxMultilingualTTS)
        speak = lambda text: model.generate(text, language_id=code, exaggeration=exaggeration,  # noqa: E731
                                            cfg_weight=cfg, temperature=temperature)
    builtin = model.conds  # the model's own stock voice: what characters speak in
    if os.environ.get("NARRATOR_VOICE", "own").strip().lower() == "stock" and code == "en":
        # the model's own voice, a natural American accent, instead of the owner's (NARRATOR_VOICE=stock)
        print("  narrator: the model's own American English voice")
    else:
        model.prepare_conditionals(str(sample), exaggeration=exaggeration)  # the owner's voice, read from the sample once
    voices = {"narrator": model.conds}
    print(f"  voice model ready in {time.time() - t0:.0f} s")

    def pitch_of(wav) -> float | None:
        """Median pitch (Hz) of the voiced parts of a take."""
        try:
            import librosa
            import numpy as np
            y = wav.numpy().astype("float32")
            f0 = librosa.yin(y, fmin=65, fmax=500, sr=model.sr, frame_length=2048)
            rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
            n = min(len(f0), len(rms))
            voiced = f0[:n][rms[:n] > 0.3 * rms[:n].max()]
            return round(float(np.median(voiced)), 1) if len(voiced) else None
        except Exception as e:  # noqa: BLE001 - pitch is a nicety
            print(f"  pitch not measured ({str(e)[:80]})")
            return None

    pitch = {}
    for n, item in enumerate(lines):
        item = item if isinstance(item, dict) else {"text": item}
        text = " ".join(str(item.get("text") or "").split())
        if not text:
            continue
        name, voice, ref = item.get("file") or f"line_{n:02d}.wav", item.get("voice") or "narrator", item.get("ref") or ""
        character = voice != "narrator"
        try:
            key = ref or voice
            if character and key not in voices:
                if ref:  # a clip the owner provided for this kind of character
                    model.prepare_conditionals(ref, exaggeration=0.8)
                    voices[key] = model.conds
                elif item.get("own"):  # the owner's own voice plays the character
                    voices[key] = voices["narrator"]
                else:
                    voices[key] = builtin or voices["narrator"]
            model.conds = voices[key if character else "narrator"]
            expected = len(text.split()) / WORDS_PER_SECOND
            best, best_rank = None, (0.0, 0)
            for attempt in range(4):  # a take that is far too long or short is a slip of the model: take it again
                t1 = time.time()
                if character:  # a character line: the owner's own settings, a little steadier, so short lines end cleanly
                    kw = {"exaggeration": exaggeration if item.get("own") else 0.8,
                          "cfg_weight": cfg if item.get("own") else 0.4, "temperature": 0.7}
                    wav = (model.generate(text, **kw) if code == "en" else model.generate(text, language_id=code, **kw))
                else:
                    wav = speak(text)
                wav = wav.squeeze().detach().cpu()
                uncut = wav
                # no sound after the last word. A character's short line is checked closely; a narration line
                # is longer and has its own pauses, so it is only cut when it runs far past its words, and only
                # at a real pause near the time the words should be over (never at a mere dip in loudness).
                keep = (tail_cut(wav.numpy(), model.sr, expected) if character else
                        tail_cut(wav.numpy(), model.sr, expected, over=(1.35, 0.5), dip_ok=False))
                keep = min(keep, voiced_end(wav.numpy()[:keep], model.sr))  # and nothing unvoiced trailing after the voice
                keep = min(keep, noise_tail(wav.numpy()[:keep], model.sr))  # nor a rough, garbled sound after the last word
                if wav.numel() - keep > int(model.sr * 0.15):
                    print(f"  {name}: {(wav.numel() - keep) / model.sr:.1f} s of sound after the last word removed")
                wav = fade_out(wav[:keep], model.sr)
                seconds = wav.numel() / model.sr
                longest = (1.2 * expected + 0.3) if character else (1.6 * expected + 0.8)
                static = noise_burst(wav.numpy(), model.sr)  # a burst of hiss inside the line: take it again
                # the real pace is nearer 3.5 words a second than WORDS_PER_SECOND: under 0.45 of the time,
                # about a third of the words are missing
                if (0.3 if character else 0.45) * expected <= seconds <= longest and not static:
                    break
                rank = (static, wav.numel())  # if no take is right, the one with the least noise, then the shortest
                if seconds >= 0.3 * expected and (best is None or rank < best_rank):
                    best, best_rank = wav, rank
                print(f"  {name}: take {attempt + 1} " + (f"has {static:.1f} s of noise in it" if static else
                      f"is {seconds:.1f} s for a {expected:.1f} s line") + ", again")
            else:
                if best is None:
                    raise RuntimeError("could not be spoken properly after 4 takes")
                wav, seconds = best, best.numel() / model.sr
        except Exception as e:  # noqa: BLE001
            if not character:
                sys.exit(f"Line {n + 1} failed ({str(e)[:200]}): {text!r}")
            print(f"  {name}: character line skipped ({str(e)[:120]})")  # the video works without it
            continue
        pcm = (wav.clamp(-1, 1) * 32767).to(torch.int16).numpy().tobytes()
        with wave.open(str(out / name), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(model.sr)
            f.writeframes(pcm)
        if os.environ.get("VOICE_KEEP_RAW") == "1":  # for the ending check: the same take before anything was cut
            with wave.open(str(out / f"raw_{name}"), "wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(model.sr)
                f.writeframes((uncut.clamp(-1, 1) * 32767).to(torch.int16).numpy().tobytes())
        pitch[name] = pitch_of(wav)
        print(f"  {name} [{voice}]: {seconds:.1f} s of speech in {time.time() - t1:.0f} s, pitch {pitch[name]} Hz")
    (out / "pitch.json").write_text(json.dumps(pitch), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
