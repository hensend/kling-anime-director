# From approved beats to a connected clip

The preset reflects measured behavior on an earlier 45-second Kling 4.5 workflow. Verify current limits and input support. Adapt for short shots or a different model.

## Cast and sheet

Use stable role IDs. In private cast records include two distinguishing drawn features, silhouette, age range, palette, voice register, tempo, gait, dominant hand, gear and approved art location. Repeat the relevant subset in each prompt. Assign light by subject and side to prevent color swaps. Include a design variant for changed gear. Check the sheet visually for unwanted text, hidden spoilers, conflicting object states or unrelated people.

From a private working directory replace TOOL with the absolute scripts directory. A plus sign begins a row. Fractional crops follow an at sign.

~~~text
python TOOL/sheet.py sheet.png 1920x1080 suit.png@0,0,1,1 latch.png + bay.png
python TOOL/bigsheet.py next.png last.png a.png b.png c.png d.png + gear.png pier.png
python TOOL/check.py part.txt 3
~~~

The second layout takes exactly four design tiles, the previous frame in panel 5 at up to 1230 × 698, and tiles 6 onward below. Use relevant props in spare slots. Avoid adding absent cast. Use the flexible first layout for other arrangements and update panel numbers. Favor clear design art over staged poses. Reserve the only action image for the real previous ending.

A historical test with the large panel gave a 1.001 scale ratio and 409 of 422 matching points in agreement. A small-panel trial reproduced one foreground subject at 75% size. Those results do not guarantee future matches. Avoid large mouths, hands in mid-gesture and dark silhouettes at joins.

## Prompt structure

Use [the working sample](../examples/part.txt). Its line means “You were there.” Verify translation, intended speaker and emotional delivery with the script. Give the full header again for every part. For a moving fight seam use the [fight handoff](fight.md) instead of the frozen start and quiet tail below. For quiet continuations begin with “PANEL 5 comes alive. For the first second nothing changes. Match framing, scale, light and color. Only breath moves.” Then follow the action. A fixed end image can force repetition. Reserve it for a deliberate controlled change.

Each timed line gets one drawable action and at most one utterance. Use Japanese brackets around speech and an uppercase speaker tag. Record approved translations separately. Describe grip, screen side and resulting movement. After a hard cut repeat equipment and position. For a surprise, specify its earliest appearance in the cast block and relevant beat. Put only intended visible lettering and timing in WHOLE VIDEO.

## Timing observations

- A place panel returns in the film. After a location is destroyed or left, remove its panel from the next sheet unless a flashback needs it, and name the new ground, walls and horizon in every beat set there. Observed once: a collapsed rooftop reappeared at street level because its panel and the previous last picture both still showed it.
- The preset holds the sheet for six frames, then cuts. Start prompt timing at the cut. Allow up to 44 story seconds in a 45-second request. Confirm actual head trim. One observed hold lasted 52 frames.
- Start with two to four takes and up to six or seven short lines. Give a long glide fewer lines. Declare each timed hard cut in THE FILM and on the corresponding beat. Keep the movement continuous within each take.
- Lines late in a long take sometimes slipped 2–5.5 seconds. One action-heavy sequence slipped over nine. Place crucial words near a take's start. Leave roughly eight seconds after the final line starts, ten or more after spectacle. Use an explicit cut to regain timing.
- Write four to five quiet seconds at the end as a buffer. Trim unused stillness after checking the last word and ambient tail. Aim for about one second of stillness across a seam when the pace warrants it.
- Diagnose FIX items against the chosen preset. LOOK flags are estimates. The checker cannot see the sheet, confirm narrative clarity, verify acting or quote live prices.
