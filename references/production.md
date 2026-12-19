# Production and assembly

## Submit only the agreed work

Confirm the connected provider's current model ID, durations, aspect, reference modes, sound and pricing. Show a table of times, action, dialogue and translations. Itemize drawings, clip seconds, resolution, audio, upscales and total quoted cost. State any additions to the supplied script. Reuse explicit approval within scope. Stop before an unapproved charge or disclosure.

Use the provider's supported upload, confirmation, estimate, submit and job-status interfaces. Upload only approved assets for the job. Never search unrelated logs for upload links or guess output URLs. Keep signed links out of reports. Store a local job record before submission with input revision, approved cap, quote and status. Add the returned ID immediately. On timeout reconcile against job history before retrying. While it runs, prepare the next text and subtitle draft. A dependent render needs the actual accepted preceding frame. If disconnected, provide the prompt, sheet, settings and pending status.

## Local commands

Work in a dedicated private project folder with backups. Substitute the absolute scripts directory for TOOL. Use constant 24 fps clips with audio, normalized before measuring. Assembly scales every clip to 1888 × 1072 and uses stereo 44.1 kHz. Preserve original masters separately. Generated sidecars such as last.png, starts.json, subs.ass and see.jpg are replaceable. Choose new movie filenames each time.

~~~text
python TOOL/opening.py 01.mp4
python TOOL/strip.py 01.mp4 head.jpg 0 24 2
python TOOL/film.py cut01.mp4 1
python TOOL/opening.py 02.mp4 last.png compare.jpg
python TOOL/match.py last.png 02.mp4 6
python TOOL/film.py cut02.mp4 2
python TOOL/joins.py cut02.mp4 seam.jpg 1032
python TOOL/subs.py cut02.mp4 subtitled02.mp4 2
~~~

The frame numbers are illustrative. Confirm the first clean frame with the strip, especially after flashes or a dark opening. The opening detector assumes a sheet and compares the first detected film frame. Use first 0 for a clean source. In film.json make one entry per part. End is exclusive. Example for 1032 usable frames in the first part follows.

~~~json
{"parts":{"1":{"first":6,"end":1038},"2":{"first":6,"cut":true,"echo":false}}}
~~~

Use the assembled last.png before building the next sheet. Archive a numbered copy before the next assembly. Each starts.json value is [first assembled frame, raw head trim]. Verify each join at speed, then step through with strip.py. To provide a short preview use a local FFmpeg command with START set to five seconds before the join, clamped to zero.

~~~text
ffmpeg -n -ss START -i cut02.mp4 -t 11 -c:v libx264 -c:a aac preview.mp4
~~~

| Observation | Choice to test |
|---|---|
| Scale within roughly 1%, most features agree, same pose | Default local flow correction. Compare sharpness and moving edges in both directions. |
| Small global scale difference with aligned features | Use match.py measurements in zoom [scale,left,top,startFrame,endFrame] using the 848-wide coordinate system. Inspect eased crop. |
| Local drift on textured, static regions | Configure bend per bend.py header. Run python TOOL/bend.py 2 before assembly. Needs at least 70 frames after the trim. Inspect see.jpg. |
| Poor matches, changed anatomy, more than about 5% drift or new angle | Prefer an intentional cut on movement with cut true. Disable echo if needed. Avoid forcing a warp. |
| Opening from black | dark true skips image matching and previous audio tail. |

If matching fails on flat art, compare manually. Echo reverses a short previous tail. Disable it for speech and transients. Use carry [start,end] in previous raw seconds only for safe ambience. Mute accepts an array of four-time envelopes. Fade takes start and end in raw seconds. Custom effects.py runs only with --effects and must be trusted.

Optional transcribe.py CLIP [START END] uses faster-whisper, a small Japanese transcription model that may download on first use. Excerpts also require ffmpeg on PATH. Check actual speech by ear if available. Use subs.json with raw clip seconds and optional BGR outline colors. Verify captions after trims and leave more than 0.7 seconds between starts. The local FFmpeg build needs the ass filter.

~~~json
{"lines":[[1,3.25,5.1,"A","You were there."]],"ink":{"A":"303030"}}
~~~

Keep the clean and subtitled exports separate. Check the delivered copy at its actual resolution. Report costs and remaining uncertainties.
