"""bend.py N : makes bendN.npy = how part N opens on exactly the last picture, every face and thing bent on its own (for joins where they grew or moved by different amounts, so one zoom would melt somebody). film.py uses it. Shows the way back in see.jpg.
film.json, part N: "bend": {"last": "05_last.png", "boxes": {"C": [0, 0, 290, 400], ...}, "frames": 60, "rest": true, "hand": [[[[a, b, c], [d, e, f]], [[x, y], ...]], ...]}
Boxes in 848x480 pixels of the last picture, one per face or thing. "hand" = pieces too plain to match (a glowing ball): matrix last -> new picture, and the points where it holds."""

import json
import sys
import cv2
import numpy as np

W, H, s = 1888, 1072, 1888 / 848
p = int(sys.argv[1])
cv2.setRNGSeed(1)
C = json.load(open("film.json", encoding="utf8"))["parts"][str(p)]
b = C["bend"]
last, boxes, hand, first = b["last"], b["boxes"], b.get("hand", []), C.get("first", 5)
A = cv2.resize(cv2.imread(last), (W, H), interpolation=cv2.INTER_LANCZOS4)
c = cv2.VideoCapture(C.get("src", f"{p:02d}.mp4"))
fr = []
for i in range(first + 70):
    ok, f = c.read()
    fr.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4))
fr = fr[first:]
B = fr[0]
g = [cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 2.5) for x in (A, B)]
k = cv2.SIFT_create(12000, contrastThreshold=0.015)
(ka, da), (kb, db) = (k.detectAndCompute(x, None) for x in g)
if da is None or db is None or len(db) < 2:
    raise SystemExit("Too few features. Inspect the seam visually.")
m = [
    a
    for a, b in cv2.BFMatcher().knnMatch(da, db, k=2)
    if a.distance < 0.78 * b.distance
]
if len(m) < 3:
    raise SystemExit("Too few matches. Inspect the seam visually.")
P = np.float32([ka[x.queryIdx].pt for x in m])
Q = np.float32([kb[x.trainIdx].pt for x in m])
out = []
for n, (x0, y0, x1, y1) in boxes.items():
    i = (
        (P[:, 0] >= x0 * s)
        & (P[:, 0] < x1 * s)
        & (P[:, 1] >= y0 * s)
        & (P[:, 1] < y1 * s)
    )
    assert i.sum() >= 4, (n, i.sum())
    M, ok = cv2.estimateAffinePartial2D(
        P[i], Q[i], ransacReprojThreshold=7, maxIters=20000
    )
    ok = ok.ravel().astype(bool)
    print(
        n,
        i.sum(),
        "matches",
        ok.sum(),
        "agree, scale",
        round(1 / np.hypot(M[0, 0], M[1, 0]), 3),
    )
    out.append((M, P[i][ok]))
for M, q in hand:
    M = np.array(M, float)
    M[:, 2] *= s
    out.append((M, np.float32(q) * s))
w, h = W // 4, H // 4
y, x = np.mgrid[:h, :w].astype(np.float32)
y, x = y * 4 + 1.5, x * 4 + 1.5
F = np.zeros((h, w, 2), np.float32)
N = np.zeros((h, w), np.float32)
for M, q in out:
    d = np.full_like(x, np.inf)
    for px, py in q:
        np.minimum(d, np.hypot(x - px, y - py), out=d)
    wt = 1 / (d / 40 + 1) ** 4 * np.exp(-((d / 700) ** 2)) + 1e-9
    F[..., 0] += wt * (M[0, 0] * x + M[0, 1] * y + M[0, 2] - x)
    F[..., 1] += wt * (M[1, 0] * x + M[1, 1] * y + M[1, 2] - y)
    N += wt
F = cv2.resize(
    cv2.GaussianBlur(F / N[..., None], (0, 0), 10),
    (W, H),
    interpolation=cv2.INTER_CUBIC,
)
X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
warp = lambda a, G: cv2.remap(
    a, X + G[..., 0], Y + G[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
)
if b.get(
    "rest", True
):  # what is still off; "rest": false where a thing is drawn differently (a sword): following it would tear
    gr = lambda a: cv2.resize(
        cv2.cvtColor(a, cv2.COLOR_BGR2GRAY),
        (W // 2, H // 2),
        interpolation=cv2.INTER_AREA,
    )
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(
        gr(A), gr(warp(B, F)), None
    )
    F = F + cv2.GaussianBlur(cv2.resize(f, (W, H)) * 2, (0, 0), 8)
np.save(f"bend{p}.npy", F.astype(np.float16))
print(
    "difference",
    abs(A.astype(int) - B).mean().round(1),
    "->",
    abs(A.astype(int) - warp(B, F)).mean().round(1),
)
ease = lambda q: 1 - (q := min(max(q, 0), 1)) ** 2 * (3 - 2 * q)
T = [
    cv2.resize(t, (640, 363), interpolation=cv2.INTER_AREA)
    for t in [A, warp(B, F)]
    + [warp(fr[j], F * ease(j / 60)) for j in (10, 20, 30, 40, 50)]
    + [fr[60], B]
]
cv2.imwrite("see.jpg", np.vstack([np.hstack(T[i : i + 3]) for i in (0, 3, 6)]), [1, 88])
