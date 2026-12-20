---
name: kling-anime-director
description: Plan, prompt, assemble or review original anime with Kling, especially connected clips, character consistency, sakuga action, fight choreography, impact animation, dialogue timing and visual continuity. Use for a single requested stage or a full film.
---

# Kling Anime Director

Start at the requested stage. A critique, script, quote or prompt alone leaves generation off. Preserve approved lines, order, chosen method and budget. Distinguish proposed changes from approved material. Apply project-specific choices over the defaults below.

Keep projects outside this skill folder. For a new production run `python scripts/director.py init PROJECT` from the skill root with an external directory. Resume by reading that project's preferences, last accepted state and pending jobs. Keep scripts, media, observations and cost records local to the project.

| Task | Read | Deliver |
|---|---|---|
| Develop or challenge an idea | [Story and pacing](references/story.md) | Rules, character choices, time plan, clue audit and smallest fix for contradictions |
| Direct a scene | [Camera, combat and sound](references/direction.md) | Staging and sound beats with the reason for each cut |
| Build prompts or sheets | [Prompt workflow](references/prompt.md) and [sample](examples/part.txt) | Timed prompt, panel map, dialogue with translations and checker results |
| Generate or assemble | [Production](references/production.md) | Confirmed inputs, quote, job record, checked join and cumulative cut |
| Track changes or lessons | [Project records](references/records.md) | Updated local state, scoped preferences and versioned experiments |
| Examine a clip or film | [Review](references/review.md) | Playback coverage, timestamped evidence, prioritized repairs and unverified details |

## Fight direction (default for high-energy combat)

For an action reference, duel, team battle or fight prompt, read [the fight guide](references/fight.md), [direction](references/direction.md) and [prompt format](references/prompt.md) before drafting. Use the reference's rhythm, color separation, changes of drawing technique and physical consequences. Honor requests for an unbroken shot. Otherwise cut on action. Skip the quiet-scene take and stillness defaults for these fights.

For energetic fights default to traveling camera paths with visible changes of perspective. Use the high-mobility section of the fight guide for camera and ranged powers. For decisive hits and power collisions read [impact screens](references/impact.md). Default to explosive full-frame palette changes and moving silhouettes. Build the numbered drawings directly into the contact beat. Before any fight generation apply the **space, speed and weight** checks in the fight guide. Validate the actual prompt against the staging record. Reject impossible reach, newly appearing obstacles, slow attack travel and late reactions. Review the returned footage separately. Feedback on a test updates future direction. Leave footage untouched unless the user asks for editing.

For a full plan deliver a tactical objective, timed shot and sound map, panel assignments, clean provider prompt, state changes, and playback checks. For a prompt alone return only the requested text. Keep analysis and JSON out of the model input. Use [the duel](examples/duel.txt) and [its record](examples/duel.json) as format examples. Run the fight check when files and Python are available. In chat-only environments perform the same checks by hand and label them manual. Resolve bundled paths relative to this SKILL.md in Claude Code and Codex. Use only tools available in the current host.

## Production loop

1. Lock what the viewer must understand and which fact stays hidden. Read the preceding accepted frame and state. Write the proposed exit state. Account for each change on screen or through a motivated time jump.
2. For noncombat scenes use a moving camera and a few sustained takes by default. A line needs room for the listener's reaction. Show who caused an impact and what remains afterward. Run the prompt check before rendering.
3. Check the actual provider, model, supported inputs, quote and authorization. Obtain any missing permission for external uploads or charges. Do not resubmit unknown jobs or extend approval to unpriced retries. If tools are missing, deliver the local package and say exactly what remains.
4. Review the returned media, compare it with the intended state, fix locally where possible, and log the observed exit. Build a continuation from the accepted frame. Check the join in motion with sound. Supply the join preview and the assembled film when requested.
5. After the final edit review in sequence. Record exceptions, actual costs and lessons. Keep raw material, private feedback and experiments out of the distributed skill.

Tools assume the bundled sheet preset and 24 fps assembly. For different models, frame rates or creative requirements, adapt the plan and explain incompatible checks. Numerical observations are starting estimates from earlier productions.
