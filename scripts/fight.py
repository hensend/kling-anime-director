"""Check a fight prompt and its companion state. No provider calls."""
import argparse
from pathlib import Path
import re
import math

import director
import impact
from check import check


def check_staging(scene, rows):
    plans = scene.get("staging")
    if not isinstance(plans, list) or len(plans) != len(scene["exchanges"]):
        raise ValueError("supply one staging record per exchange (see examples/duel.json)")
    lines = {float(a): line.casefold() for a, _, line in rows}
    for record, exchange in zip(plans, scene["exchanges"]):
        prep, hit, result, _, target, _ = exchange
        prefix = f"{hit}s {target}: "
        if not isinstance(record, dict):
            raise ValueError(prefix + "invalid staging record")
        for key in ("gap", "closing", "reach", "travel", "reaction_delay",
                    "hit_sound_delay", "accent_delay"):
            value = record.get(key)
            if key in ("hit_sound_delay", "accent_delay") and value is None:
                continue
            if type(value) not in (float, int) or not math.isfinite(value) or value < 0:
                raise ValueError(prefix + "invalid " + key)
        remaining = record["gap"] - record["closing"]
        if not 0 <= remaining <= record["reach"] or not record["reach"]:
            raise ValueError(prefix + "impossible reach or overshoot")
        setup = " ".join(line for t, line in lines.items() if prep <= t < hit)
        for key, source in (("approach", setup), ("reaction", lines[hit])):
            phrase = record.get(key)
            if not isinstance(phrase, str) or not phrase.strip() or phrase.casefold() not in source:
                raise ValueError(prefix + "missing prompt evidence for " + key)
        if target.casefold() not in lines[hit]:
            raise ValueError(prefix + "target missing from contact beat")
        if not 0 < record["travel"] <= hit - prep + 1e-6:
            raise ValueError(prefix + "travel outside preparation")
        if record["reaction_delay"] >= result - hit:
            raise ValueError(prefix + "reaction must start before consequence")
        reason = record.get("timing_reason")
        if isinstance(reason, str) and reason.strip():
            continue
        for key, limit in (("travel", 0.25), ("reaction_delay", 0.085),
                           ("hit_sound_delay", 0.085), ("accent_delay", 0.085)):
            if record.get(key) is not None and record[key] > limit:
                raise ValueError(prefix + key + " too slow for fast combat")


def inspect_plan(text, scene, panels, previous=None):
    if panels < 1:
        raise ValueError("supply the actual sheet panel count")
    director.validate(scene, previous or {})
    fix, look, info = check(text, panels, fight=True)
    if fix:
        raise ValueError(" / ".join(fix))
    rows = re.findall(r"^([\d.]+)\s*[-–]\s*([\d.]+)\s*\|\s*(.+)$", text, re.M)
    starts = {float(a) for a, _, _ in rows}
    if abs(float(rows[-1][1]) - scene["duration"]) > .001:
        raise ValueError("prompt and state durations differ")
    cuts = [a for a, _, line in rows if line.upper().startswith("HARD CUT")]
    header = re.search(r"^THE FILM:.*$", text, re.M)
    if not header or not re.search(r"[0-9.]+\s*(?:s|seconds?)\b", header[0], re.I):
        raise ValueError("declare story seconds in THE FILM")
    declaration = re.search(r"hard cuts only at ([0-9., ]+)", header[0], re.I)
    planned = re.findall(r"\d+(?:\.\d+)?", declaration[1]) if declaration else []
    if list(map(float, cuts)) != list(map(float, planned)):
        raise ValueError("declare hard cuts in THE FILM")
    if not scene.get("exchanges"):
        raise ValueError("supply at least one exchange")
    for prep, contact, result, limb, target, effect in scene["exchanges"]:
        if not (prep < contact < result and {prep, contact, result} <= starts):
            raise ValueError("preparation, contact and consequence need ordered beat starts")
        if not all(isinstance(x, str) and x.strip() for x in (limb, target, effect)):
            raise ValueError("record limb, target and effect")
    check_staging(scene, rows)
    impact.validate(scene, rows)
    for key in ("motion", "sound", "damage", "landmark", "light"):
        if key not in scene["exit"]:
            raise ValueError("missing exit field " + key)
    return info, look


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", type=Path)
    parser.add_argument("scene", type=Path)
    parser.add_argument("panels", type=int)
    parser.add_argument("previous", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        info, notes = inspect_plan(
            args.prompt.read_text(encoding="utf-8-sig"),
            director.read(args.scene), args.panels,
            director.read(args.previous) if args.previous else None,
        )
    except (ValueError, TypeError, KeyError, OSError) as error:
        parser.error(str(error))
    print(info)
    for note in notes:
        print("LOOK", note)
    print("Fight records checked. Review staging and sound in playback.")
