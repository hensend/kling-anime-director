"""Check timed beats against the long-take sheet workflow. LOOK items require review."""

import math
import re
import sys
from pathlib import Path

LATE = (
    2.0,
    5.5,
)  # seconds a line came late inside a long take; on time after a written hard cut
BLOCKS = {
    "sheet rule": r"REFERENCE SHEET",
    "FACES": r"^FACES",
    "LOOK": r"^LOOK",
    "VOICES": r"^VOICES",
    "AUDIO": r"^(AUDIO|SOUND)",
    "WHOLE VIDEO": r"^WHOLE VIDEO",
    "sheet held, then hard cut": r"HARD CUT",
}


def signs(s):
    return len(re.sub(r"[\s。、！？…―ー・「」!?.,~〜-]", "", s))


def check(text, panels=0, *, fight=False):
    fix, look = [], []
    beats = [
        (float(a), float(b), t)
        for a, b, t in re.findall(
            r"^(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*\|\s*(.*)$", text, re.M
        )
    ]
    if not beats:
        return ["no beats found, write them as '0.0-2.4 | what happens'"], [], ""
    end = beats[-1][1]
    header = re.search(
        r"^THE FILM:.*?(\d+(?:\.\d+)?)\s*(?:s|seconds?)\b", text, re.M | re.I
    )
    if header and abs(float(header[1]) - end) > 0.01:
        fix.append(f"declared duration {header[1]} differs from last beat {end}")

    # clock
    if beats[0][0] != 0:
        fix.append(f"first beat starts at {beats[0][0]}, not 0.0")
    for (a, b, _), (c, d, _) in zip(beats, beats[1:]):
        if abs(b - c) > 0.01:
            fix.append(f"gap or overlap: one beat ends at {b}, the next starts at {c}")
    for a, b, _ in beats:
        if b <= a:
            fix.append(f"beat {a}-{b} runs backwards")
    if end > 44:
        fix.append(
            f"film ends at {end}; 44.0 is the most, the sheet needs the rest of the 45 s"
        )

    # takes: Kling cuts at every beat that names a new angle (pilot part 3 never mentions cuts), unless the text forbids it
    every = not re.search(
        r"no (other )?cuts|unbroken|long takes?|continuous shot|hard cuts only at",
        text,
        re.I,
    )
    written = {a for a, _, t in beats if re.match(r"(THE )?HARD CUT", t, re.I)}
    cuts = {0.0} | written
    declared = set()
    for m in re.findall(
        r"hard cuts?[^.|\n]{0,40}? at ((?:\d+(?:\.\d+)?(?:, | and )?)+)", text, re.I
    ):
        declared.update(float(x) for x in re.findall(r"\d+\.\d+|\d+", m))
    if declared and declared != written:
        fix.append(
            f"declared cuts {sorted(declared)} disagree with beats {sorted(written)}"
        )
    cuts.update(declared)
    if every:
        cuts |= {a for a, _, _ in beats}
    cuts = sorted(c for c in cuts if c < end)
    for a, b in zip(cuts, cuts[1:] + [end]):
        if b - a > 15:
            look.append(
                f"long take {a}-{b}: lines in it come 2 to 5.5 s late. Fine if nothing needs an exact time; a written hard cut pulls it back"
            )
    if every and len(beats) > 15:
        look.append(
            f"{len(beats)} beats, all hard cuts: prefer fewer cuts and longer shots"
        )

    if re.search(r"PANEL \d+ comes alive", beats[0][2]) and not re.search(
        r"first second nothing changes", beats[0][2]
    ):
        look.append(
            "first beat: after 'PANEL n comes alive' write 'For the first second nothing changes: the same framing, the same light, only their breath.' (worked once: pilot part 7 opened 0.9% off; without it 3 to 52% wider)"
        )

    # lines
    said = 0
    for a, b, t in beats:
        lines = re.findall(r"「([^」]+)」", t)
        said += len(lines)
        if len(lines) > 1:
            fix.append(
                f"{a}-{b}: {len(lines)} lines in one beat. Part 6 had this: both came 7 to 9 s late. One line per beat"
            )
        for q in lines:
            need = signs(q) / 4 + 0.5
            take = max(c for c in cuts if c <= a)
            late = 0 if a - take < 1 else LATE[1]
            big = [
                x
                for x, _, u in beats
                if x < a
                and re.search(
                    r"fills the whole picture|wall of \w* ?fire|explo|collaps|IMPACT FRAME",
                    u,
                )
            ]
            if big and a + 6.5 + need > end - 2:
                look.append(
                    f"{a}-{b}: 「{q}」 comes after the spectacle at {big[-1]}: lines after a fire wave ran 3 to 6.5 s late (pilot part 6), this one may end at {a + 6.5 + need:.1f} of {end}. At most two lines after a spectacle, the last one starting by {end - 16.5:.1f}"
                )
            stop = min([c for c in cuts if c > a] + [end])
            if signs(q) / 6 > b - a:
                look.append(
                    f"{a}-{b}: 「{q}」 is too long for {b - a:.1f} s; give it about {need:.1f}"
                )
            if a + late + need > end:
                fix.append(
                    f"{a}-{b}: 「{q}」 may be spoken as late as {a + late:.1f} and the film ends at {end}. Start it at {max(0, end - late - need):.1f} or earlier, or put a hard cut right before it"
                )
            elif stop < end and a + late + need > stop + 1 and not every:
                look.append(
                    f"{a}-{b}: 「{q}」 may come as late as {a + late:.1f}, after the hard cut at {stop}: it may be lost. Start it earlier or give it its own cut"
                )

        if lines and not re.search(r"VOICE[^「]{0,12}\b[A-Z]{2,}", t):
            fix.append(
                f"{a}-{b}: say who speaks: VOICE, NAME, feeling and sound: 「...」"
            )

    # ending
    a, b, t = beats[-1]
    if "「" in t:
        look.append(
            "a line in the last beat: the last picture should be held and silent"
        )
    if fight and b - a < 3:
        look.append('Short moving exit. Verify enough clean motion survives the trim.')
    elif b - a < 3:
        look.append(
            f"last beat is only {b - a:.1f} s: delays eat it. End on a picture held 3 to 4 s"
        )
    if re.search(r"\b(wide|far away|pulls? back|tiny)\b", t) and not re.search(
        r"\b(large|close|title)\b", t
    ):
        look.append(
            "last picture is wide: people shrink to a few pixels. Say how large the faces are"
        )

    # sheet
    m = re.search(r"sheet of (\d+)", text)
    panels = panels or (int(m[1]) if m else 0)
    named = set()
    for g in re.findall(r"PANELS? ((?:\d+(?:, | and | to |[-–])?)+)", text):
        n = [int(x) for x in re.findall(r"\d+", g)]
        named |= (
            set(range(n[0], n[-1] + 1))
            if re.search(r"\d(?: to |[-–])\d", g)
            else set(n)
        )
    if panels and named - set(range(1, panels + 1)):
        fix.append(
            f"names panel {sorted(named - set(range(1, panels + 1)))}, the sheet has {panels}"
        )
    if panels and set(range(1, panels + 1)) - named:
        look.append(
            f"panel {sorted(set(range(1, panels + 1)) - named)} is on the sheet but never named: Kling copies it anyway"
        )
    if re.search(
        r"storyboard|(framed|staged|posed)[^.]{0,30} like PANEL", text, re.I
    ) and not re.search(r"no storyboard", text, re.I):
        fix.append("storyboard or pose panels: can make motion stiff. Designs only")

    # blocks and words
    miss = [k for k, r in BLOCKS.items() if not re.search(r, text, re.M)]
    if not said:
        miss = [k for k in miss if k != "VOICES"]
    if miss:
        fix.append("missing: " + ", ".join(miss))
    w = re.search(r"^WHOLE VIDEO.*", text, re.M)
    if w and not re.search(r"no subtitles", text, re.I):
        look.append("WHOLE VIDEO should say 'no subtitles'")
    if w:
        for q in sorted(
            set(
                re.findall(
                    r"\b[A-Z]{4,}(?: [A-Z0-9]{2,})+\b", "\n".join(t for *_, t in beats)
                )
            )
        ):
            if (
                not re.search(
                    r"^(HARD CUT|VOICE|THE|SLOW|PURE|EXTREME|LAST|FIRST|PANEL)|MOTION|PICTURE|SILENCE",
                    q,
                )
                and q not in w[0]
            ):
                look.append(
                    f"'{q}' in the beats: if it is writing on screen, list it with its time in WHOLE VIDEO"
                )

    if len(text) > 32768:
        fix.append(f"{len(text)} characters, the limit is 32,768")
    elif not 5000 <= len(text) <= 12000 and end > 30:
        look.append(f"{len(text)} characters; our good 45 s texts had 7,600 to 10,900")
    if not fight and len(cuts) > 4:
        fix.append(f"{len(cuts)} takes exceed the four-take preset")
    if re.search(r"\balready (burning|falling|on fire|flying|tilting)", text):
        look.append("Is the cause visible in this or the previous scene?")
    return (
        fix,
        look,
        f"{len(beats)} beats, {len(cuts)} takes, {said} lines, {end} s film, quote {math.ceil(end) + 1} s including the sheet",
    )


if __name__ == "__main__":
    fix, look, info = check(
        Path(sys.argv[1]).read_text("utf8"),
        int(sys.argv[2]) if len(sys.argv) > 2 else 0,
    )
    print(info)
    [print("FIX ", x) for x in fix]
    [print("LOOK", x) for x in look]
    print("nothing to fix" if not fix else f"{len(fix)} to fix")
    sys.exit(bool(fix))
