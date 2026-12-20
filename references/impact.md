# Impact screens

Use on the collision that changes the fight. The default is a violent change in the entire drawing, including the ground, silhouette and brightest area. Keep the point of contact readable across radically different pictures. Leave lesser blows in the normal rendering style. For a 15 to 20 second clip start with one decisive burst. Use the existing fight guide's measured limits and its all-frame review.

## Choose what the audience should see

| Mode | Use | What moves |
|---|---|---|
| eruption | Decisive power or crushing blow, default | Compress to a gold contour, cut to vermilion and black, break out in cyan on violet, blow the shape beyond the paper, carry expanding fractures into cobalt. |
| strike | A sharp fast physical counter | Follow a narrow contact seam into a wedge and then the target leaving the frame. |
| portraits | Opponents who know one another | Exchange the lit and shadowed faces across the same contact axis, then reveal both fighters being thrown apart. |
| expression | A deliberate monochrome character beat | Crop tighter on the same identifiable grin or brow. Change teeth, ink mass and expression each time. The contour becomes the shock shape. |

The example colors are art direction. Retain the logic when varying hues. If the prior shot is already blue start in warm darkness, then switch to a contrasting field. Identity lives in the outline, costume cut, pose and screen side during the burst. State that the usual lighting and costume colors are suspended only for this instant. Restore them immediately afterward. Color changes alone fail if the pose, crop and pressure front stay still.

## Design the burst

1. Establish the shooter and receiver, attack path and terrain in normal light. Follow a moving attack into its last few centimetres. Never wait in a held impact pose.
2. Fix the origin to a point on the actual target. Give it a screen location, such as the dent in a shield just below center. Each new drawing inherits the last contour or force direction. Name the dark shape and the light shape. Preserve a clean gap between silhouettes.
3. Match geometry to momentum. Use a disk for opposed beams, crescent for a sweep, cone for a straight, column for an upward blow or ground ring for a slam. Let the peak cross the edges of the picture and obscure the horizon. Give the nearest pieces thick ragged outlines and the distant silhouette a clean edge. Keep the attack stopped on the target. Debris and pressure continue beyond it.
4. Move the camera into the compression, keep the contact axis legible through the graphic changes and leave with the fastest fragment. Inside a burst change the drawing, not the participants. Reference boards are consecutive full-screen pictures. Never send a tiled collage as the action itself. No stray glyphs, symbols, unrelated eyes or inherited watermarks.
5. Snap to a changed state. Specify where the target is already going, the persistent damage, and the next defensive action. Sound once at contact with sub-bass at release and the environment answering later. Preserve ongoing motion on both boundaries.

For an established personal rivalry an opponent can be reflected in an identifiable eye before the hit. Keep its owner's face and identifying feature in the frame. Avoid inserting an isolated eye or a third character. A callback needs prior setup. Use a lower-contrast treatment for flash-sensitive viewers, avoiding repeated bright and dark alternation.

## Write and check

Use [the sample record](../examples/duel.json) and [timed prompt](../examples/duel.txt). Add an optional impacts list. Each entry has at (contact time in story seconds), mode, seconds, source and target with their sides, anchor, shape, vector and release. For expression add owner (source or target) and feature. For vertical attacks use above and below. For a shield use its rim and its caster as a single target. The default duration is 0.4 seconds for eruption and 0.3 for the other modes. Treat this as a model timing request. Do not promise exact frames.

Run python scripts/impact.py examples/duel.json. Copy each numbered passage after the contact description at the printed time, omitting the leading timestamp. Keep everything on that beat's single line. Set accent_delay to 0 on that exchange. Run python scripts/fight.py examples/duel.txt examples/duel.json 4 using actual project paths and panel count. For manual use follow the same structure. The checker tests timing and exact text against the generated plan. It does not verify the actual pictures.

After rendering inspect every source frame in order. Record the real contact frame, the first and last burst frames, the distinct drawings and the first normal frame. Check whether the background really changed hue, silhouette size changed, force crossed the frame edge, body moved immediately and damage survived. Check playback and audio too. Log absent colors or missing motion even when the count is correct. If the palette stayed fixed, remove global color locks during the burst, simplify to three graphic colors per drawing and describe the field first. If the model freezes, shorten to the four-drawing strike and carry a moving contour across the return. Never assume a retry or an edit is authorized.

## First eruption trial

In one 480p Kling 4.5 Preview precision render with separate character references, an island struck a water barrier. A request for five numbered drawings over 0.45 s yielded five color phases lasting 19 frames at 24 fps (0.79 s). Every source frame was checked. Zero-based frames 159-160 had a gold axis on navy, 161-164 yellow rings on red, 165-169 cyan debris with yellow circles, 170-173 black ink on white and 174-177 pink cracks on deep blue. The third phase kept a gold circle rather than the exact requested palette. The circular shape linked the changing fields. Keep eruption as the first choice for large power collisions.

The barrier visibly yielded around frame 147, about 12 frames before the color burst. The prompt placed a separate dent sentence before the drawings. When immediate onset matters, make drawing one the dent itself, keep a sliver of daylight in the preceding beat and place recoil on the return to normal color. This proposed timing fix needs another trial. Reserve roughly 0.8 s of room inside the action beat for a five-phase burst without requesting a longer hold. Do not treat the exposure pattern as deterministic. The other modes have only offline tests.

## Visual study

The [episode 1074 analysis](https://fullfrontal.moe/sakuga-espresso-one-piece-1074/) illustrates the repeated pose, expanding ground effects and changes of value. The [episode 1121 gallery](https://animecorner.me/one-piece-episode-1121-delivers-another-spectacle-for-garps-fight-and-backstory-with-kuzan/) shows opposing portraits and motivated reflections. These are observations from published images. The sequences and timings above are original recipes for Kling, not measured exposure sheets from those episodes.
