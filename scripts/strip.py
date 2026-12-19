import sys
import subprocess
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw

f, out, a, b, st = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
F = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 480, 272
v = np.frombuffer(
    subprocess.run(
        [
            F,
            "-v",
            "error",
            "-ss",
            f"{max(0, (a - 0.5) / 24):.4f}",
            "-i",
            f,
            "-frames:v",
            str(b - a),
            "-vf",
            f"scale={W}:{H}",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ],
        capture_output=True,
    ).stdout,
    np.uint8,
).reshape(-1, H, W, 3)[::st]
T = Image.new("RGB", (W * 4, H * ((len(v) + 3) // 4)))
for k, x in enumerate(v):
    im = Image.fromarray(x)
    ImageDraw.Draw(im).text((4, 3), f"f{a + k * st}", fill="yellow")
    T.paste(im, (k % 4 * W, k // 4 * H))
T.save(out, quality=86)
