"""subs.py FILM.mp4 OUT.mp4 N : burns English subtitles into parts 1..N. Free, local; run film.py first.
subs.json: {"lines": [[part, start, end, "A", "text"], ...], "ink": {"A": "303030"}}; start and end = seconds in the RAW clip (from transcribe.py), turned into film time here."""

import json
import subprocess
import sys
import imageio_ffmpeg

C = json.load(open("subs.json", encoding="utf8"))
PART = {
    int(k): v for k, v in json.load(open("starts.json")).items()
}  # starts.json: written by film.py
LINES = C["lines"]
INK = {
    "A": "0A0060",
    "B": "6A2400",
    "C": "144A00",
    "D": "00506A",
    **C.get("ink", {}),
}  # outline in a very dark red, blue, green, yellow (BGR)


def times(n):
    """film times: shown at least 1.4 s and .35 s past the voice, but never into the next line"""
    L = sorted(
        (
            PART[p][0] / 24 + a - PART[p][1] / 24,
            PART[p][0] / 24 + b - PART[p][1] / 24,
            w,
            x,
        )
        for p, a, b, w, x in LINES
        if p <= n
    )
    out = []
    for i, (a, b, w, x) in enumerate(L):
        b = max(b + 0.35, a + 1.4)
        b = min(b, L[i + 1][0] - 0.04) if i + 1 < len(L) else b
        assert a >= 0 and b - a > 0.7, (a, b, x)
        out.append((a, b, w, x))
    return out


if __name__ == "__main__":
    film, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    t = lambda s: f"{int(s // 3600)}:{int(s // 60) % 60:02d}:{s % 60:05.2f}"
    ass = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1888\nPlayResY: 1072\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    ass += "".join(
        f"Style: {w},sans-serif,66,&H00FFFFFF,&H00{c},&H64000000,-1,1,5,2,2,160,160,62,1\n"
        for w, c in INK.items()
    )
    ass += "\n[Events]\nFormat: Layer, Start, End, Style, Text\n" + "".join(
        f"Dialogue: 0,{t(a)},{t(b)},{w},{{\\fad(60,90)}}{x}\n"
        for a, b, w, x in times(n)
    )
    open("subs.ass", "w", encoding="utf-8-sig").write(ass)
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-v",
            "error",
            "-n",
            "-i",
            film,
            "-vf",
            "ass=subs.ass",
            "-c:v",
            "libx264",
            "-crf",
            "19",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            out,
        ],
        check=True,
    )
    print(out, len(times(n)), "lines")
