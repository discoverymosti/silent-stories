"""
Ending check for the cloned voice: are the last words of a line cut off?

Speaks story lines in the owner's cloned voice exactly as a video does, keeps every take both as the model
made it ("raw") and as the video uses it ("used": after the end-of-line cleaning in clone_voice.py and the
pause trimming in pipeline.py), and lets a speech-to-text model write down what it hears in each. A line
whose "used" take has lost words that its "raw" take still had is being cut too early.

  python scripts/voice_endcheck.py voice/sample.mp3 Hindi OUT_DIR
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

LINES = {
    "hindi": [
        "पुष्कर के ऊँट मेले में गोलू को धूल में पड़ा एक मोटा बटुआ मिला।",
        "बटुए में नोटों की गड्डी थी और एक अमीर व्यापारी की तस्वीर।",
        "उधर घर पर माँ की दवा का बिल तीन दिन से बाकी था।",
        "गोलू ने नोट गिने, पैसे बिल से कहीं ज़्यादा थे।",
        "तभी उसने देखा, वही व्यापारी भीड़ में घबराया हुआ कुछ ढूँढ रहा है।",
        "एक कदम आगे बढ़ता तो बटुआ लौट जाता, एक कदम पीछे हटता तो दवा आ जाती।",
        "आप क्या करते? पैसे रख लेते या बटुआ लौटा देते?",
        "गोलू ने गहरी साँस ली और व्यापारी के कंधे पर हाथ रखा।",
        "व्यापारी की आँखें भर आईं, उसने माँ की दवा का पूरा खर्च उठाया।",
        "उस दिन गोलू ने सीखा कि ईमानदारी कभी खाली हाथ नहीं लौटाती।",
    ],
    "english": [
        "Your phone screen is rated in nits, and most people have no idea what that means.",
        "A nit measures how much light the screen pushes out toward your eyes.",
        "Outdoors, sunlight washes out anything dimmer than about one thousand nits.",
        "That is why the same photo looks great inside and grey on the street.",
        "The big number on the box is usually the peak, not what you get all day.",
        "So before you buy, look for the brightness the phone can actually hold.",
    ],
}
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
CLEAN_TAKE = (f"highpass=f=60,{TRIM},areverse,{TRIM},areverse,"
              "silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-50dB")  # as in pipeline.cloned_voice


def seconds(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def words(text: str) -> list[str]:
    return [w for w in re.sub(r"[।,.?!;:\"'’‘“”—-]", " ", text.lower()).split() if w]


def main() -> int:
    sample, language, out = Path(sys.argv[1]), sys.argv[2].strip().lower(), Path(sys.argv[3])
    lines = LINES.get(language) or LINES["english"]
    out.mkdir(parents=True, exist_ok=True)
    clean = out / "sample.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(sample), "-map", "0:a:0", "-vn", "-af",
                    "highpass=f=60,silenceremove=start_periods=1:start_threshold=-42dB:stop_periods=-1:"
                    "stop_duration=0.7:stop_threshold=-42dB,dynaudnorm=f=500:g=31:p=0.7", "-t", "30", "-ar", "44100",
                    "-ac", "1", str(clean)], check=True)
    (out / "lines.json").write_text(json.dumps(lines, ensure_ascii=False), encoding="utf-8")
    subprocess.run([sys.executable, str(Path(__file__).with_name("clone_voice.py")), str(clean), str(out / "lines.json"),
                    str(out), language], check=True, env={**os.environ, "VOICE_KEEP_RAW": "1"})
    from faster_whisper import WhisperModel
    model = WhisperModel(os.environ.get("ENDCHECK_MODEL", "medium"), device="cpu", compute_type="int8")
    code = {"hindi": "hi", "english": "en"}.get(language, None)

    def heard(path: Path) -> str:
        import numpy as np
        pcm = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(path), "-f", "s16le", "-ac", "1",
                              "-ar", "16000", "-"], capture_output=True, check=True).stdout
        audio = np.frombuffer(pcm, dtype=np.int16).astype("float32") / 32768.0
        segs, _ = model.transcribe(audio, language=code, beam_size=5, condition_on_previous_text=False)
        return " ".join(s.text.strip() for s in segs).strip()

    lost_lines = 0
    for n, text in enumerate(lines):
        raw, cut, used = out / f"raw_line_{n:02d}.wav", out / f"line_{n:02d}.wav", out / f"used_{n:02d}.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(cut), "-af", CLEAN_TAKE, "-ar", "44100",
                        "-ac", "1", str(used)], check=True)
        h_raw, h_used = heard(raw), heard(used)
        # only the script's last word counts (speech-to-text spells and splits the other words its own way each time)
        want = words(text)[-1]
        was, now = (max((SequenceMatcher(None, want, w).ratio() for w in words(h)[-2:]), default=0.0)
                    for h in (h_raw, h_used))
        lost = was >= 0.6 > now
        verdict = ("ENDING LOST: " + want if lost else
                   "last word heard differently: " + " ".join(words(h_used)[-1:]) if was > now else "ending kept")
        lost_lines += lost
        print(f"ENDCHECK line {n + 1}: {len(text.split())} words | raw {seconds(raw):.1f} s -> used {seconds(used):.1f} s | {verdict}")
        print(f"ENDCHECK   script: {text}")
        print(f"ENDCHECK   raw   : {h_raw}")
        print(f"ENDCHECK   used  : {h_used}")
    print(f"ENDCHECK result: {lost_lines} of {len(lines)} lines lost words at the end")
    return 0


if __name__ == "__main__":
    sys.exit(main())
