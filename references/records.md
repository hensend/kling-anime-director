# Private working records

Use a fresh folder outside the skill and any published tree. Run from the skill root with PROJECT replaced by its external path.

~~~text
python scripts/director.py init PROJECT
python scripts/director.py check PROJECT examples/scene.json
python scripts/director.py accept PROJECT PROJECT/observed.json
python scripts/director.py experiment PROJECT PROJECT/trial.json
python scripts/director.py score PROJECT
~~~

## State

Keep the approved text in script.txt and stable design, voice and equipment by role in cast.json. For the first plan copy [scene.json](../examples/scene.json) into the project. For each subsequent part copy the last accepted exit verbatim to entry. Use flat keys for location, time, injuries, armor, held objects, screen direction, identity, knowledge, light, sound and emotional state. Track doors, debris and spent resources. Keep lost items explicitly absent. Add new keys to exit with a cause.

Each beat contains start, end, intensity from 1 to 10 and a visible purpose. Cover the entire intended edited duration. Check for mismatches. After playback replace estimates with the accepted observations and add a review string with time range, coverage and exceptions. Accept writes a new numbered JSON file. It checks record consistency only. Inspect the underlying video separately. When recutting, fork the project at the last valid part and recheck downstream entries and subtitle offsets.

## Feedback and experiments

Record a preference once with scope, origin and date. Distinguish confirmed instructions from proposed defaults and individual exceptions. Keep a short append-only feedback.jsonl history. A single failed shot is evidence about the shot. Promote a technique after repeated tests or an explicit creative decision.

Archive the exact prompt and sheet locally by revision. Compare versions by changing one variable while keeping model, resolution, duration and source constant where possible. Record unsuccessful trials as well as successes. Use null for unavailable measurements. Example input to experiment follows.

~~~json
{
 "model":"Kling", "version":"4.5 preview", "prompt":"r02/part.txt", "sheet":"r02/sheet.png",
 "duration":21, "resolution":"480p", "expected":"same red latch size",
 "observed":"opening wider", "timing":{"speechDelaySeconds":1.1},
 "identity":"visor stable", "join":{"scale":0.96}, "cost":null,
 "feedback":null, "lesson":"compare a larger continuation tile in the next approved trial"
}
~~~

Compare take count, action density, speech drift, stable features, seam scale and cost per usable second within each model version. Do not pool trials across changed models without labeling that uncertainty.
