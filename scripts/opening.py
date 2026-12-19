"""opening.py CLIP [LAST.png [OUT.jpg]]: first look at a clip that came back. Free, local.
Prints the first film frame (after the held sheet), every jump that may be a cut (look at them: a flash or an impact frame jumps too),
and, with LAST.png (the last picture of the part before), how exactly the clip opens on it; OUT.jpg shows both side by side.
Size 0.99 to 1.01 with most points agreeing = plain join in film.py. Anything else: ../references/production.md, joins table."""

import subprocess
import sys
import cv2
import numpy as np
import imageio_ffmpeg

F = imageio_ffmpeg.get_ffmpeg_exe()
clip, last, out = (sys.argv[1:] + [None, None])[:3]
W, H = 848, 480


def frames(vf, size, n=None):
    raw = subprocess.run(
        [
            F,
            "-v",
            "error",
            "-i",
            clip,
            "-vf",
            vf,
            "-vsync",
            "0",
            *(["-frames:v", str(n)] if n else []),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-",
        ],
        capture_output=True,
    ).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3)


a = frames("scale=160:90", (160, 90)).mean(axis=3)
d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
first = (
    int(next((i for i, x in enumerate(d[:120]) if x > 20), d[:14].argmax())) + 1
)  # the sheet is held 5 to 13 frames (once 52), then one big jump
print(
    f"{len(a)} frames, first film frame {first} (0-based, the value for film.json 'first')"
)
print(
    "jumps over 28 (frame, film second):",
    [
        (int(i) + 1, round(float(i + 1 - first) / 24, 1))
        for i in np.flatnonzero(d > 28)
        if i + 1 > first
    ]
    or "none",
)
still = len(d) - next((k for k, x in enumerate(d[::-1]) if x > 0.5), len(d))
print(
    f"picture still from frame {still} to the end ({(len(a) - still) / 24:.1f} s); 'end' may cut into it only after the last spoken word"
)
if last:
    A = cv2.resize(cv2.imread(last), (W, H), interpolation=cv2.INTER_AREA)
    B = frames(f"select=eq(n\\,{first}),scale={W}:{H}", (W, H), 1)[0]
    g = lambda x: cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 1.5)
    s = cv2.SIFT_create(6000, contrastThreshold=0.02)
    (ka, da), (kb, db) = (s.detectAndCompute(g(x), None) for x in (A, B))
    if da is None or db is None or len(db) < 2:
        raise SystemExit("Too few features. Inspect the seam visually.")
    m = [
        p
        for p, q in cv2.BFMatcher().knnMatch(da, db, k=2)
        if p.distance < 0.75 * q.distance
    ]
    if len(m) < 3:
        raise SystemExit("Too few matches. Inspect the seam visually.")
    M, ok = cv2.estimateAffinePartial2D(
        np.float32([ka[x.queryIdx].pt for x in m]),
        np.float32([kb[x.trainIdx].pt for x in m]),
        ransacReprojThreshold=3,
        maxIters=20000,
    )
    size = float(np.hypot(M[0, 0], M[1, 0]))
    n = int(ok.sum())
    print(
        f"opening against {last}: size {size:.3f}, moved {M[0, 2] * 1888 / W:.0f},{M[1, 2] * 1888 / W:.0f} px (of 1888), {n} of {len(m)} points agree"
    )
    print(
        "->",
        "plain join"
        if abs(size - 1) < 0.012 and n > 0.6 * len(m)
        else "NOT the same picture: zoom, or 'cut': true on a frame of another angle (../references/production.md)",
    )
    if out:
        cv2.imwrite(out, np.hstack([A, B]), [cv2.IMWRITE_JPEG_QUALITY, 88])
