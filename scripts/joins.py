"""joins.py FILM OUT.jpg FRAME...: for each join frame (first frame of the new part) prints change, light and sharpness around it and draws the frames."""

import sys
import subprocess
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw

F = imageio_ffmpeg.get_ffmpeg_exe()
film, out, joins = sys.argv[1], sys.argv[2], list(map(int, sys.argv[3:]))
W, H = 944, 536
rows = []
for n in joins:
    a = max(0, n - 4)
    v = subprocess.run(
        [
            F,
            "-v",
            "error",
            "-ss",
            f"{max(0, a - 0.5) / 24:.4f}",
            "-i",
            film,
            "-frames:v",
            "50",
            "-vf",
            f"scale={W}:{H}",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ],
        capture_output=True,
        check=True,
    ).stdout
    v = np.frombuffer(v, np.uint8).reshape(-1, H, W, 3)
    g = v.astype(float).mean(3)
    sh = [abs(np.diff(x, axis=0)).mean() + abs(np.diff(x, axis=1)).mean() for x in g]
    print(
        "join",
        n,
        "\n change",
        [round(abs(g[i + 1] - g[i]).mean(), 1) for i in range(len(g) - 1)],
        "\n light",
        [round(x.mean(), 1) for x in g[::3]],
        "\n sharp",
        [round(x, 1) for x in sh[::3]],
    )
    r = Image.new("RGB", (4 * 480, 2 * 272))
    for k, i in enumerate((3, 4, 5, 8, 11, 16, 28, 45)):
        if i >= len(v):
            continue
        im = Image.fromarray(v[i]).resize((480, 272))
        ImageDraw.Draw(im).text((5, 4), f"{a + i - n:+d}", fill="yellow")
        r.paste(im, (k % 4 * 480, k // 4 * 272))
    rows.append(r)
T = Image.new("RGB", (1920, 544 * len(rows)))
[T.paste(r, (0, 544 * k)) for k, r in enumerate(rows)]
T.save(out, quality=88)
