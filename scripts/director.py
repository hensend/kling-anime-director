"""Private project records. No network or generation calls."""

import argparse
import json
import math
from pathlib import Path

WEIGHTS = dict(
    story=20,
    identity=15,
    camera=15,
    animation=15,
    continuity=10,
    sound=10,
    pacing=10,
    originality=5,
)
ROOT = Path(__file__).resolve().parents[1]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, value):
    with path.open("x", encoding="utf8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def init(folder):
    require(
        not folder.resolve().is_relative_to(ROOT),
        "choose a private folder outside the skill",
    )
    folder.mkdir(parents=True, exist_ok=True)
    files = {
        "preferences.json": {
            "confirmed": [],
            "proposed": [],
            "avoid": [],
            "scope": "project",
        },
        "cast.json": {},
        "film.json": {"parts": {"1": {}}},
        "subs.json": {"lines": [], "ink": {}},
        "jobs.json": {},
        "scores.json": dict.fromkeys(WEIGHTS),
        "findings.json": [],
        "script.txt": "",
        "experiments.jsonl": "",
        "feedback.jsonl": "",
        ".gitignore": "*\n",
    }
    require(
        not any((folder / key).exists() for key in files), "project files already exist"
    )
    (folder / "accepted").mkdir(exist_ok=False)
    for name, value in files.items():
        if isinstance(value, str):
            with (folder / name).open("x", encoding="utf8") as handle:
                handle.write(value)
        else:
            save(folder / name, value)


def validate(scene, previous):
    require(
        type(scene["part"]) is int and scene["part"] == previous.get("part", 0) + 1,
        "accept parts in order",
    )
    start, end = scene["entry"], scene["exit"]
    require(
        isinstance(start, dict) and isinstance(end, dict) and start and end,
        "empty state",
    )
    require(
        all(isinstance(v, str) and v.strip() for v in [*start.values(), *end.values()]),
        "use flat state keys with explicit text values",
    )
    if previous:
        prior = previous["exit"]
        mismatch = [
            k for k in sorted(set(prior) | set(start)) if start.get(k) != prior.get(k)
        ]
        require(
            not mismatch, "entry differs from previous exit: " + ", ".join(mismatch)
        )
    require(
        set(start) <= set(end),
        "retain previous keys, mark lost or offscreen explicitly",
    )
    changed = {k for k in end if start.get(k) != end[k]}
    require(
        changed == set(scene["causes"]),
        "document each changed field: " + str(sorted(changed)),
    )
    require(
        all(isinstance(s, str) and s.strip() for s in scene["causes"].values()),
        "each change needs a visible cause or motivated time jump",
    )
    duration = scene["duration"]
    require(
        type(duration) in (int, float) and math.isfinite(duration) and duration > 0,
        "invalid duration",
    )
    clock = 0
    for a, b, intensity, purpose in scene["beats"]:
        require(
            abs(a - clock) < 0.001
            and b > a
            and 1 <= intensity <= 10
            and purpose.strip(),
            f"invalid pacing at {clock}",
        )
        clock = b
    require(abs(clock - duration) < 0.001, "pacing does not cover duration")
    return changed


def score(values):
    require(values.keys() == WEIGHTS.keys(), "score every category")
    require(
        all(type(x) in (int, float) and 0 <= x <= 10 for x in values.values()),
        "each score must be 0 to 10, leave unverified categories unscored",
    )
    return round(sum(values[k] * w for k, w in WEIGHTS.items()) / 10, 2)


def experiment(folder, record):
    for field in (
        "model",
        "version",
        "prompt",
        "sheet",
        "duration",
        "resolution",
        "expected",
        "observed",
        "timing",
        "identity",
        "join",
        "cost",
        "feedback",
        "lesson",
    ):
        require(field in record and str(record[field]).strip(), f"missing {field}")
    with (folder / "experiments.jsonl").open("a", encoding="utf8") as file:
        file.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["init", "check", "accept", "experiment", "score"]
    )
    parser.add_argument("folder", type=Path)
    parser.add_argument("file", type=Path, nargs="?")
    args = parser.parse_args()
    folder = args.folder.resolve()
    require(not folder.is_relative_to(ROOT), "use an external project directory")
    if args.action == "init":
        return init(folder)
    archive = folder / "accepted"
    require(archive.is_dir(), "initialize project first")
    if args.action == "score":
        return print(score(read(folder / "scores.json")), "/ 100")
    require(args.file, "provide a JSON input file")
    item = read(args.file)
    if args.action == "experiment":
        return experiment(folder, item)
    entries = sorted(archive.glob("*.json"))
    previous = read(entries[-1]) if entries else {}
    changes = validate(item, previous)
    print("Changed fields:", sorted(changes))
    if args.action == "accept":
        require(
            isinstance(item.get("review"), str) and item["review"].strip(),
            "record observed review first",
        )
        save(archive / f"{item['part']:06}.json", item)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(str(exc))
