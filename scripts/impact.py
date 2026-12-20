"""Build numbered full-screen impact prompts. Standard library only."""
import argparse
import json
import math
from pathlib import Path

MODES = {
    "eruption": [
        "Midnight blue fills the frame. A narrow gold contour compresses around {anchor}. The rest falls into shadow.",
        "The whole sky burns vermilion. The subject becomes a flat black cutout. A lemon-yellow {shape} tears open at {anchor}.",
        "Violet ground, electric cyan spray. The {shape} doubles in size {vector}. Broken chunks streak past the lens.",
        "Bone-white field. A tiny ragged black silhouette inside the {shape}. Its outer edge rips beyond the picture, leaving torn brush streaks {vector}.",
        "Deep cobalt floods back. Hot pink fractures race {vector} through the expanding {shape}. The subject is displaced with it."
    ],
    "strike": [
        "Charcoal field, ivory dry brush. The two contours squash together at {anchor}.",
        "Burnt orange fills the frame. A black silhouette buckles around a thin yellow seam at {anchor}.",
        "Ultraviolet field. A cyan {shape} erupts {vector} from that seam. Elongated edges rake past the lens.",
        "Cream field, splintered black ink. The {shape} tears off the edge {vector}, dragging the target silhouette with it."
    ],
    "portraits": [
        "Pale aqua ground. Indigo brush shadows carve the attacker, {source}, leaning into contact. Keep the near shoulder oversized.",
        "Mulberry ground. Chalk-white reverse values carve the receiver, {target}, recoiling. Keep the contact edge on the same side.",
        "Deep navy ground. Both silhouettes crush into one molten orange seam at {anchor}.",
        "Apricot field. The silhouettes separate around a torn black {shape} bursting {vector} past the frame edge."
    ],
    "expression": [
        "Black field. Rough white edges pick out {feature} and the whole face of {owner}.",
        "Punch in on {feature}. The expression tightens. Dry vertical ink scratches crowd the margins.",
        "Extreme crop. White breaks into the shadow mass as {feature} stretches along the force. Keep the identifying contour.",
        "The same contour splinters into a black {shape} on warm paper, rushing {vector} from {anchor}."
    ],
}


def phrase(item, key):
    value = item.get(key)
    if not isinstance(value, str) or not value.strip() or any(c in value for c in "\r\n|"):
        raise ValueError("need a single-line impact field " + key)
    return value.strip()


def burst(item):
    mode = item.get("mode", "eruption")
    if mode not in MODES:
        raise ValueError("unknown impact mode")
    fields = {k: phrase(item, k) for k in
              ("source", "target", "anchor", "shape", "vector", "release")}
    if mode == "expression":
        fields["owner"] = phrase(item, "owner")
        if fields["owner"] not in ("source", "target"):
            raise ValueError("choose source or target for the expression")
        fields["owner"] = fields[fields["owner"]]
        fields["feature"] = phrase(item, "feature")
    drawings = MODES[mode]
    seconds = item.get("seconds", .4 if mode == "eruption" else .3)
    if type(seconds) not in (int, float) or not .25 <= seconds <= .5:
        raise ValueError("reserve 0.25 to 0.5 seconds for this short burst")
    numbered = " ".join(f"({i}) {line.format(**fields)}" for i, line in enumerate(drawings, 1))
    color = ("Replace the entire palette each drawing, including shadows and background. "
             if mode != "expression" else "Keep monochrome, change the ink masses each drawing. ")
    return (
        f"At contact replace the entire image for {seconds:g} seconds with {len(drawings)} "
        "different full-screen drawings in rapid succession. One picture at a time. "
        f"Keep {fields['source']} and {fields['target']} on their sides. "
        + color + "No panels, lettering, held pose or overlay. " + numbered
        + " Normal color snaps back mid-motion. " + fields["release"]
    )


def validate(scene, rows):
    events = scene.get("impacts", [])
    if not isinstance(events, list):
        raise ValueError("impacts must be a list")
    beats = {float(a): (float(b), line) for a, b, line in rows}
    used = set()
    for item in events:
        if not isinstance(item, dict):
            raise ValueError("invalid impact record")
        hit = item.get("at")
        if type(hit) not in (int, float) or not math.isfinite(hit) or hit in used:
            raise ValueError("need a unique impact time")
        used.add(hit)
        matches = [i for i, row in enumerate(scene["exchanges"]) if row[1] == hit]
        if not matches or hit not in beats:
            raise ValueError("impact must start on a listed contact")
        i = matches[0]
        if scene["staging"][i].get("accent_delay") != 0:
            raise ValueError("set accent_delay to zero at contact")
        end, line = beats[hit]
        wording = burst(item)
        if hit + item.get("seconds", .4 if item.get("mode","eruption") == "eruption" else .3) > end + .0001:
            raise ValueError("impact overruns its contact beat")
        if wording not in line:
            raise ValueError(f"{hit}s impact differs from generated text. Run impact.py and insert its line at contact.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    args = parser.parse_args()
    try:
        events = json.loads(args.scene.read_text(encoding="utf-8-sig"))["impacts"]
        for item in events:
            print(item["at"], burst(item))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
