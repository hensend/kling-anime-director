"""Optional Japanese speech check. Requires faster-whisper and ffmpeg on PATH."""

import subprocess
import sys
import tempfile
import os
from faster_whisper import WhisperModel

f, a, hint = sys.argv[1], 0.0, None
if len(sys.argv) > 3:
    work = tempfile.TemporaryDirectory()
    piece = os.path.join(work.name, "piece.wav")
    a, b = float(sys.argv[2]), float(sys.argv[3])
    hint = (sys.argv[4:] or [None])[0]
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-ss",
            str(a),
            "-t",
            str(b - a),
            "-i",
            f,
            "-ac",
            "1",
            "-ar",
            "16000",
            piece,
        ],
        check=True,
    )
    f = piece
s, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
    f,
    language="ja",
    vad_filter=False,
    word_timestamps=True,
    condition_on_previous_text=False,
    initial_prompt=hint,
)
for x in s:
    print(
        f"{x.start + a:.1f}-{x.end + a:.1f}",
        x.text,
        round(x.no_speech_prob, 2),
        " ".join(f"{w.word}@{w.start + a:.1f}" for w in x.words),
        flush=True,
    )
print("done")
