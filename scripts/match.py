"""match.py LAST.png CLIP FRAME : how much larger the last picture is than the new part's first one -> (scale, left, top) for ZOOM in film.py, in 848-wide pixels."""

import sys
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg

W, H = 848, 480
last, clip, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
A = cv2.resize(cv2.imread(last), (W, H), interpolation=cv2.INTER_AREA)
v = subprocess.run(
    [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-v",
        "error",
        "-i",
        clip,
        "-vf",
        f"select=eq(n\\,{n}),scale={W}:{H}",
        "-frames:v",
        "1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-",
    ],
    capture_output=True,
).stdout
B = np.frombuffer(v, np.uint8).reshape(H, W, 3)
g = [cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 1.5) for x in (A, B)]
k = cv2.SIFT_create(4000)
(ka, da), (kb, db) = (k.detectAndCompute(x, None) for x in g)
if da is None or db is None or len(db) < 2:
    raise SystemExit("Too few features. Inspect the seam visually.")
m = [
    a for a, b in cv2.BFMatcher().knnMatch(da, db, k=2) if a.distance < 0.7 * b.distance
]
if len(m) < 3:
    raise SystemExit("Too few matches. Inspect the seam visually.")
M, ok = cv2.estimateAffinePartial2D(
    np.float32([ka[x.queryIdx].pt for x in m]),
    np.float32([kb[x.trainIdx].pt for x in m]),
    ransacReprojThreshold=2,
)
s = np.hypot(M[0, 0], M[1, 0])
print(
    f"{ok.sum()} of {len(m)} points agree; scale {1 / s:.4f}, left {M[0, 2]:.1f}, top {M[1, 2]:.1f}, turn {np.degrees(np.arctan2(M[1, 0], M[0, 0])):.2f} deg"
)
