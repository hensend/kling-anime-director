# Kling Anime Director

A skill for directing an original anime short from story logic through the final audio and picture review. It combines an agent-readable [workflow](SKILL.md) with local Python tools for timed prompts, continuity, reference sheets, editing and subtitles.

## Fight direction for Claude Code and Codex

Ask either host to use kling-anime-director for an original sakuga fight. Try “Plan a 19-second reversal on a damaged bridge. Give me the timed Kling prompt, fight record and handoff. Stay offline.”

Read the [fight guide](references/fight.md), [prompt](examples/duel.txt) and [companion state](examples/duel.json). Each exchanges row holds preparation start, contact start, consequence start in seconds, attacking limb, target and visible effect. The three times must be ordered prompt beat starts. Record motion, sound, damage, landmark and light at exit. Append the preceding accepted JSON path for later parts.

~~~sh
python scripts/fight.py examples/duel.txt examples/duel.json 4
~~~

The fight checker also requires one staging entry per exchange. For older records add the staging list illustrated in the duel example before checking a new prompt. See [space, speed and weight](references/fight.md) for units and visual checks. The numerical check tests your blocking assumptions. Verify the rendered positions and reactions visually.

The sample has 19 story seconds plus one second for the sheet preset. Its seven takes deliberately exceed the quiet-scene preset. Use fight.py for combat and check.py for ordinary scenes. In a Claude chat without local tools upload the skill ZIP where custom skills are supported or supply SKILL.md and the linked text files for manual planning. Never assume access to a generator.

## Impact screens

For the optional impact plan in the duel example, run `python scripts/impact.py examples/duel.json`. The [guide](references/impact.md) explains how to place the numbered drawings and check the prompt with fight.py. Existing records without impacts still work.

## Try it offline

Use Python 3.10 or newer in a virtual environment. On Windows substitute `py -3` for `python` if needed. From the repository root, try the text tools with no extra packages.

~~~sh
python scripts/check.py examples/part.txt 3
python scripts/director.py init ../private-production
python scripts/director.py check ../private-production examples/scene.json
~~~

The [sample](examples/part.txt) follows a pilot releasing a cabin. Change the declared 20 seconds to 24 and the checker flags the mismatch. The [scene record](examples/scene.json) shows how the latch, cable and cabin change together. Acceptance requires an observed review.

For the video tools and synthetic tests run the following.

~~~sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
~~~

Use an FFmpeg build with libx264, AAC and ASS subtitle support. Set IMAGEIO_FFMPEG_EXE if the bundled binary lacks a filter. Optional speech transcription requires faster-whisper and may download model weights. The tests use generated patterns and audio tones in a temporary folder.

## Use as a skill

Place the folder under the host's skills directory as `kling-anime-director`. For Codex the default location is `~/.codex/skills/kling-anime-director`. For Claude Code use `~/.claude/skills/kling-anime-director`. Start a new session and ask for a specific stage.

> Use the Kling Anime Director skill to plan a 90-second rescue. Give the warning two meanings, check the timeline, and write the first prompt. Keep this offline.

| Stage | Guide |
|---|---|
| Story logic and emotional pacing | [Story](references/story.md) |
| Moving shots, combat and sound | [Direction](references/direction.md) |
| Sheet layout and timed dialogue | [Prompting](references/prompt.md) |
| Assembly, troubleshooting and subtitles | [Production](references/production.md) |
| Preferences, continuity and experiments | [Project records](references/records.md) |
| Evidence and optional scoring | [Review](references/review.md) |

## Scope and privacy

The 45-second preset reflects earlier Kling 4.5 trials. Verify current settings, availability and prices through the connected service. Rendering requires a separate provider integration. The local tools do not submit paid jobs. Video interpretation depends on the host's media capabilities. The score calculator uses supplied observations.

Keep each production outside this repository. Do not commit media, cast records, authorized links, project histories or private feedback. The distribution includes only text, code and an anonymous example. Works with role IDs and user-supplied design assets.
