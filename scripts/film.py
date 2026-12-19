"""film.py OUT.mp4 N : joins parts 1..N of the film in the current folder. Free, local. Each part: cut the sheet, fix its sound, soften the join, carry the echo over.
film.json: {"parts": {"1": {...}, "2": {...}}}; per part, all optional (seconds and frames count in the RAW clip unless it says film):
 src    file, default 01.mp4, 02.mp4 ...           first  first film frame after the sheet, default 5        end   raw frame to stop before
 zoom   [scale, left, top, from, to]: part opens wider than the last picture (numbers from match.py); eased back between these two film frames
 bend   {...}: every face bent on its own, run bend.py N first (see there); "fine": 3 in it = old picture gone in 3 frames, not 7 (when an expression differs: no double face)                                      dark  true: starts in the black the last part ends in
 cut    true: a plain hard cut into this part (it opens on another picture than the last one; bending would smear two pictures)
 ease   [shape, fine]: frames over which the join eases back, default [30, 7]; longer only while nobody moves after the join
 mute   [[fade out from, silent from, silent to, back at], ...]      fade  [from, to] of the last note          carry [from, to] of the part before, laid under a silent start"""

import json
import os
import subprocess
import sys
import wave
import tempfile
import importlib.util
import cv2
import numpy as np
from PIL import Image
import imageio_ffmpeg

F, R, FPS = imageio_ffmpeg.get_ffmpeg_exe(), 44100, 24
W, H = 1888, 1072  # size of Kling's 1080p; the 480p parts are enlarged to it
C = json.load(open("film.json", encoding="utf8"))[
    "parts"
]  # {"1": {"src": "01.mp4", "first": 5}, "2": {...}}
G = lambda p, k, d=None: C[str(p)].get(k, d)
effects = None
if "--effects" in sys.argv[3:]:
    spec = importlib.util.spec_from_file_location("effects", "effects.py")
    effects = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(effects)
run = lambda *a, **k: subprocess.run(
    [F, "-v", "error", "-n", *map(str, a)], check=True, **k
)

ease = lambda q: (
    1 - (q := min(max(q, 0), 1)) ** 2 * (3 - 2 * q)
)  # 1 -> 0, soft at both ends


class Exact:
    """Makes a part open on exactly the last picture L: its first picture B is bent onto L (optical flow), what is left of the difference is added.
    Shape eases back over 30 frames, light and colour over 40, fine detail over 7 (longer would ghost on moving people)."""

    def __init__(s, L, B, bend=None, n=30, fine=7):
        s.n, s.fine = n, fine
        g = lambda a: cv2.resize(
            cv2.cvtColor(a, cv2.COLOR_RGB2GRAY),
            (W // 2, H // 2),
            interpolation=cv2.INTER_AREA,
        )
        f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(
            g(L), g(B), None
        )
        s.f = (
            np.load(bend).astype(np.float32)
            if bend
            else cv2.GaussianBlur(cv2.resize(f, (W, H)) * 2, (0, 0), 8)
        )
        s.x, s.y = np.meshgrid(
            np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)
        )
        d = L.astype(np.float32) - s.warp(B, 1)
        small = cv2.GaussianBlur(
            cv2.resize(d, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 8
        )
        s.low = cv2.resize(small, (W, H))
        s.high = d - s.low
        print(
            "  join: bent by up to",
            round(float(np.percentile(np.hypot(*np.moveaxis(s.f, 2, 0)), 99)), 1),
            "px, light",
            s.low.mean().round(1),
            ", rest",
            abs(s.high).mean().round(1),
        )

    def warp(s, a, w):
        return cv2.remap(
            a,
            s.x + s.f[..., 0] * w,
            s.y + s.f[..., 1] * w,
            cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE,
        ).astype(np.float32)

    def __call__(s, a, j):
        return (
            np.clip(
                s.warp(a, ease(j / s.n))
                + s.low * ease(j / 40)
                + s.high * ease(j / s.fine),
                0,
                255,
            )
            .round()
            .astype(np.uint8)
        )


def fix(A, p):
    t = np.arange(len(A)) / R
    for a, b, c, d in G(p, "mute", []):
        A = (
            A * np.interp(t, [a, b, c, d], [1, 0, 0, 1])[:, None]
        )  # fades out a-b, silent, back c-d
    if G(p, "fade"):
        a, b = G(p, "fade")
        A = A * np.interp(t, [0, a, b], [1, 1, 0])[:, None]  # the last note
    return effects.sound(A, p) if hasattr(effects, "sound") else A


out, N = sys.argv[1], int(sys.argv[2])
k = 0
snd = []
starts = {}
last = None
S = W * H * 3
if os.path.exists(out) or os.path.splitext(out)[1].lower() != ".mp4":
    raise SystemExit("Choose a new .mp4 output path")
work = tempfile.TemporaryDirectory()
video = os.path.join(work.name, "video.mp4")
audio = os.path.join(work.name, "audio.wav")
enc = subprocess.Popen(
    [
        F,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv",
        "-c:v",
        "libx264",
        "-crf",
        "18",
        "-preset",
        "medium",
        "-pix_fmt",
        "yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        video,
    ],
    stdin=subprocess.PIPE,
)
for p in range(1, N + 1):
    src = G(p, "src", f"{p:02d}.mp4")
    first = G(p, "first", 5)
    zoom, dark = G(p, "zoom"), G(p, "dark")
    j = -first
    prev = last
    starts[p] = [k, first]
    dec = subprocess.Popen(
        [
            F,
            "-v",
            "error",
            "-i",
            src,
            "-vf",
            f"scale={W}:{H}:flags=lanczos:in_color_matrix=bt709",
            "-vsync",
            "0",
            *(["-frames:v", str(G(p, "end"))] if G(p, "end") else []),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ],
        stdout=subprocess.PIPE,
    )
    while len(b := dec.stdout.read(S)) == S:
        if j >= 0:
            if zoom and j < zoom[4]:
                z, x, y, n0, n1 = zoom
                c = 1 + (z - 1) * ease((j - n0) / (n1 - n0))
                m = (
                    (1 - 1 / c) / (1 - 1 / z) * W / 848
                )  # m: share of the full crop margin left
                b = (
                    Image.frombytes("RGB", (W, H), b)
                    .transform(
                        (W, H),
                        Image.AFFINE,
                        (1 / c, 0, x * m, 0, 1 / c, y * m),
                        Image.BICUBIC,
                    )
                    .tobytes()
                )
            if prev and j < 60 and not dark and not G(p, "cut"):
                a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
                if j == 0:
                    exact = Exact(
                        np.frombuffer(prev, np.uint8).reshape(H, W, 3),
                        a,
                        *(
                            (
                                f"bend{p}.npy",
                                G(p, "bend").get("frames", 60),
                                G(p, "bend").get("fine", 7),
                            )
                            if G(p, "bend")
                            else (None, *G(p, "ease", [30, 7]))
                        ),
                    )
                b = exact(a, j).tobytes()
            last = b
            if hasattr(effects, "picture"):
                b = (
                    effects.picture(np.frombuffer(b, np.uint8).reshape(H, W, 3), p, j)
                    .astype(np.uint8)
                    .tobytes()
                )
            enc.stdin.write(b)
            k += 1
        j += 1
    if dec.wait() or j <= 0:
        raise ValueError(src)
    a = (
        np.frombuffer(
            subprocess.run(
                [
                    F,
                    "-v",
                    "error",
                    "-i",
                    src,
                    "-ac",
                    "2",
                    "-ar",
                    str(R),
                    "-f",
                    "f32le",
                    "-",
                ],
                capture_output=True,
                check=True,
            ).stdout,
            np.float32,
        )
        .reshape(-1, 2)
        .astype(float)
    )
    a = fix(a, p)[int(first / FPS * R) :]
    n = round(j / FPS * R)
    a = np.vstack([a[:n], np.zeros((max(0, n - len(a)), 2))])
    if G(p, "carry"):
        b, e = (int((t - G(p - 1, "first", 5) / FPS) * R) for t in G(p, "carry"))
        c = snd[-1][b:e][: len(a)]
        t = np.arange(len(c)) / R
        a[: len(c)] += (
            c * (np.clip(t / 0.01, 0, 1) * np.clip((t[-1] - t) / 0.3, 0, 1))[:, None]
        )
    elif (
        snd and not dark and G(p, "echo", True)
    ):  # the end of the last part rings on into this one
        e = snd[-1][-min(len(a), int(1.2 * R)) :][::-1]
        t = np.arange(len(e)) / R
        a[: len(e)] += (
            e * (10 ** (-28 * t / 20) * np.clip((1.2 - t) / 0.3, 0, 1))[:, None]
        )
    snd.append(a)
enc.stdin.close()
if enc.wait():
    raise RuntimeError("video encode failed")
A = np.vstack(snd)
assert abs(len(A) / R - k / FPS) < 0.01
print("peak", round(abs(A).max(), 2))
w = wave.open(audio, "wb")
w.setnchannels(2)
w.setsampwidth(2)
w.setframerate(R)
w.writeframes((np.clip(A, -1, 1) * 32767).astype(np.int16).tobytes())
w.close()
run(
    "-i",
    video,
    "-i",
    audio,
    "-c:v",
    "copy",
    "-c:a",
    "aac",
    "-b:a",
    "192k",
    "-movflags",
    "+faststart",
    out,
)
work.cleanup()
print(out, k, "frames", round(k / FPS, 2), "s", round(os.path.getsize(out) / 1e6), "MB")
Image.frombytes("RGB", (W, H), last).save("last.png")
json.dump(starts, open("starts.json", "w"))
print(
    "last.png = last picture, for the next sheet; starts.json = where each part starts, for subs.py and joins.py:",
    starts,
)
