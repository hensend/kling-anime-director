# Evidence-based review

Use available video inspection and audio playback tools. Select the actual requested export and verify duration, frame rate and audio availability. For a full review traverse adjoining windows from zero to the true end. Consume paginated results and record coverage by modality. Inspect the last frame separately. If visual samples are spaced apart, report that interval. If sound is unavailable, report it. Scripts and transcripts help locate events but cannot establish what was rendered.

## Three passes

1. Watch in narrative order. Before each reveal write what the viewer could currently know. Record attention changes, choices, missing causes and pauses worth protecting. Does the final action answer the opening question?
2. Compare to the approved script, sheet and last state. Inspect at high temporal density around impacts, mouth openings, joins and gestures. Check silhouette, age, proportions, markings, grip, limb count, ground contact, axis, lighting, damage and geography. Look for a sheet leak or frozen body. Follow the target of every hit through the settling frame. Replay continuous movement at normal speed before proposing edits.
3. Listen across seams without relying on captions. Check missing or duplicated words, speaker assignment, pronunciation, mouth timing, breaths, ambience, score transitions and clipping. Then check caption readability and sync. Review the final export after fixes, including the first and last frames and sound tail.

## Findings

In findings.json store an array of entries with start, end, severity, observed evidence, expected outcome, repair, confidence and verification status. Use seconds on the delivered timeline. Mark blockers for missing story events or broken delivery, major issues for distracting defects and minor issues for polish. Separate taste from defects. Example follows.

~~~json
[{"start":18.2,"end":18.5,"severity":"major","observed":"a second latch appears for eight frames","expected":"one latch","repair":"test a cut on the click","confidence":"high","status":"recheck audio and total runtime"}]
~~~

Offer the least disruptive local repair first. Distinguish free changes, optional paid changes and unresolved limitations. If a new take is justified, specify one changed variable, the affected interval and a fresh quote. Recheck neighboring scenes after any trim.

## Optional final score

Enter 0–10 values in scores.json only for categories actually observed. Use 0 for a failed requirement, 5 for a readable result with material distractions and 10 for a consistently intentional result. Attach a timestamped reason to each grade. Weights are story 20, identity 15, camera 15, animation 15, continuity 10, sound 10, pacing 10 and originality 5. Keep a partial report when evidence is missing. A numerical score never overrides an unresolved blocker.
