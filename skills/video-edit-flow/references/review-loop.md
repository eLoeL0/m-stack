# Pass-by-pass review

The author's reproducible instruction was to improve the draft in passes, leaving local notes. Use this loop for any editor or renderer. A polished first shot does not establish that the ending is earned.

## Translate feedback into an edit

Start with the newest explicit decision. Keep a short record in the working edit notes. Separate the **protected parts**, **problem and time**, **intended viewer response**, **one change to test** and **proof in the export**. A later correction supersedes the earlier direction only where they conflict. Keep rejected alternatives out of the next draft. Record a proposal as tentative until accepted.

| Note | First comparison | What would pass |
| --- | --- | --- |
| “Make it hit harder” followed by “too much going across” | Keep the downbeat. Reduce the lead-in and replace several traversals with one large move. | The user action causes the strongest change. The eye follows one result. |
| “Draw attention to the last word” | Keep its baseline through the entrance, then pull the line back. Hide nearby rings and extra sounds. | Read it once at small size. Inspect the widest intermediate frame and colour change. |
| “We don't need to read them all” | Trim the settled deck and animate minor internal details under the approach. | At speed, a viewer names the selected card and what it proves. |
| “Every beat” | Compare completed rows with the audible note onsets, including the last accent. | The structure grows once per intended note. Every fork stays visible. |
| “That ping sounds like the phone” | Solo the two events, then play the preceding scene through the alert. | Only the intended alert suggests checking a phone. |
| “Approved except for this sound” | Make a [sound-only repair](sound-design.md#repair-one-sound-in-an-approved-cut). | Hear the removed layer in isolation and confirm matching picture and timing. |

For a requested blind comparison, give the alternatives the same brief, approved assets, audio reference, non-negotiable events and delivery spec. Keep separate outputs. Verify both before assigning neutral labels, keep the mapping outside the presentation and avoid identifying metadata. Allow switching at the same time or the same story event when durations differ. Wait for the requested reveal. If the user names a winner plus an exception, take the winner as the base and replace only the chosen passage. Compare the incoming anchor, transition and outgoing frame against the source of each choice.

Use [the eFirma case](efirma.md) to see how to record *why* something was kept, where it was superseded and what is merely an implementation value. For a narrow revision, verify the changed passage and protected areas without reopening an approved creative direction.

## Check the renderer and the export

For a quick mockup, use [the sketch check](storyboard.md#show-the-decision). For production, check the following alongside the edit review. Fail a misleading or unreadable intermediate frame even when the last frame is correct.

- **Bounds.** At every required read, transform the actual glyph or object bounds to final pixels. Include rotation, zoom, overshoot, masks, the narrowest crop and the real font with localized punctuation. Compare with the visible parent and delivery safe area. Include stroke where relevant. Check the longest wide-glyph version. A character limit cannot establish fit. Inspect occlusion and contrast separately.
- **One value.** Calculate the authoritative state once per output frame. Derive label, graph endpoint, marker and fill order from that state. If the number steps at a lower rate, quantize every factual layer together. Keep monetary units and locale exact. Compare the displayed number with an independently counted set of lit elements, including during acceleration. For a graph, compare a sample of the actual plotted points to the source scale. A smooth but inaccurate graph fails.
- **Time.** Compare named planned contacts with observed first changed frames or independently measured audio attacks. Use tolerances justified by the frame interval, audio analysis window and the event's role. Include intentional lead or lag in the target. Check beginning, middle, last event and seams after retiming. Never assign the nearest arbitrary mix peak to every cut.
- **Repeatability.** Seek forward and back to the same timestamp and compare the resulting frame. Verify the soundtrack, duration, assets and cue sheet used by the preview are the intended versions in the master. Inspect both directions of every audio gap. Keep frame stepping independent of live preview performance.

### Automated measurements for generated films

The [Python checks](../scripts/checks.py) require no extra libraries. Pass measurements from the renderer, an editor export or decoded probes. They cannot infer semantic correctness, occlusion or cue identity from an arbitrary MP4. Use the same invariants directly in a non-Python renderer. The [example animatic](../scripts/animatic.py) checks text, the visible tally and the actual frame on which each ID is drawn. Follow with the decoded output pass below.

```python
from checks import check_bounds, check_count, check_sync

# Example inputs from one measured output frame, in left/top/right/bottom order.
check_bounds(frame=174, label="Headline", bounds_px=(54, 60, 558, 125),
             safe_rect_px=(32, 18, 608, 342))
check_count(frame=174, label="Orders", displayed_count=269, actual_count=269)
check_sync(intended_s={"reveal": 4.375}, measured_s={"reveal": 4.4},
           tolerance_s=1/30)
```

With a script beside the helper, import it directly. Otherwise add the skill's `scripts` directory to the process's Python search path. Supply real measurements from two sources. Do not compare the event table to itself. For instance, in a tested ticket animation one frame displayed 301 while 317 seats were lit. Both reached 500. The field moved continuously while the counter sampled at 18 Hz. Checking only the end would have missed the discrepancy.

Bounds include the edges. Cue sets must be nonempty and agree by name. Invalid measurements raise `ValueError` and failed comparisons raise `AssertionError` with the affected frame or cue. To run the helper tests use `python -B -m unittest discover -s "$SKILL/scripts" -p test_checks.py`.

## Prepare a baseline

Save the timeline and a versioned render. Keep frame rate, aspect, crop, captions, sound routing and end time representative even for a proxy. Preserve the previous approved draft. Capture an edit-decision list from source code or timeline with incoming frame, clip ID, source in, output duration, speed mapping and any intentional audio overlap. Include text-only changes and animated states even when the background never cuts.

Watch the complete draft uninterrupted if authorized. Write what you think the viewer understood and where attention first drifted. On a silent system reconstruct the story with the [three signals](watching-without-sound.md). Note the limit of that review.

## Locate joins and collect evidence

Run `python "$SKILL/scripts/review.py" "$DRAFT" "$OUT"` using the environment and a fresh absolute output directory from the inspection guide. Compare `cuts.json` with the edit list, overview and window sheets. Add missed events in a fresh run with `--add` followed by their times in seconds. Use the actual frame timestamps returned by the script. Keep the unaltered candidate list so false positives are visible.

Label each hit hard cut, composite change, screen insert, flash edge, internal movement, dissolve, or uncertain. A flash may give multiple detections for one action. A slide or masked reveal can yield none. For a split screen inspect the active region separately. Do not count chapters in a tutorial's lower third as edits in the film. The [example](worked-example.md) shows this failure mode.

Open the numbered `pairs-*.png` sheets. Match the left frame to its predecessor and the right to its successor using the timeline or a finer extraction. Verify every intended boundary, including near-black transitions. For each event check speech, nearest onset, nearest estimated beat, levels, absolute and relative gaps and any visible spectral continuation. Compare the actual performed accent to the predicted one. Check the original stereo file for loudness, not a resampled thumbnail track.

## Review in passes

- **Idea.** Put one frame of each shot on one sheet at thumbnail size, beside [the bar](idea-bar.jpg). For each shot say the idea line and repeat the belong, remove and swap tests. Replace a shot that has no idea line. Give a new medium or colour to two neighbours that look related.
- **Story.** Hide decorative layers. Summarize the cause and result of each scene. Move or remove anything without a job. Compare the version with no narration for visual proof. For a product, point to the input, response and benefit independently.
- **Movement and eye.** Run the [cut checklist](cut-checklist.md). Use actual paired frames, direction and phase. Check a sequence of consecutive joins at speed. Record the first point the eye has to hunt.
- **Sound and time.** Review speech alone, effects alone, score alone, all together, then muted. Restore natural breaths, match peaks to action, distinguish intentional drops from accidental gates. If only a finished mix exists, mark the solo checks unavailable. A missing stem cannot be reconstructed by muting the whole file.
- **Graphics and grade.** Verify every digit, separator, unit, locale, subtitle and state at native size and smallest required crop. Compare the first stable frame to the last. Check pointer overlap, logo contrast, spelling and whether a late disclaimer competes with the CTA.
- **Cold read.** Return after a break. Follow the film as an unfamiliar viewer. Retell the promise, describe the evidence and name the next action without scrubbing. Use authorized reviewer feedback if available. Turn vague comments into a testable issue. “Feels slow” might mean a repeated claim, a hidden cursor or a delayed response.

## Notes template

```text
Draft / source window / output PTS and frame / location in scene
A last target + vector / B first target + vector / intended handoff
Question before / new fact or feeling after / removal consequence
Voice word + time / source and onset / peak / nearest beat / tail / gaps
Idea | Story | Eye | Motion | Sound | Beat | Pause | Color    [keep, repair, exempt, unknown]
Evidence file and row / uncertainty / severity / owner if known
Smallest edit and expected visible or audible result
Comparison render / adjacent joins checked / verdict / remaining dependency
```

Write a command an editor can act on. For instance, “The selection disappears before the result becomes legible. Hold the selected row until the status resolves. Borrow that time from the repeated prompt. Compare muted at the intended crop.” Never write only “make it flow”.

## Repair and converge

For code-driven edits, mark **visible state changes** in addition to cuts. Include punctuation, each digit, connector arrivals, focus changes, midpoint of a flip, press feedback, notification, rapid logo substitutions and the first stable CTA. Extract the frame before and the first changed frame. A correctly scheduled key sound can accompany a digit that arrives one frame late after a floating-point time shift. Compare against the event table and use integer frame boundaries for discrete states.

Compare preserved shots at matched story positions. If 32 frames were added upstream, compare old frame `k` to new frame `k+32` after the insertion. Keep offsets piecewise across separate holds. Compare clean renders or registered crops for changes in framing, then check the encoded output. A matching duration or whole-frame similarity score can hide a one-digit error.

Change a single cause at a time in a copy. Repair story before timing, geometry before blur, edit timing before layers and mix before limiting. When a change ripples, regenerate the time map. Reinspect the preceding join, changed range, following join and final runtime. Compare the two renders at matched playback level and equal crop. Roll back changes that only shift the problem elsewhere.

Repeat detection, frame review, sound alignment, scoring and notes on the new render. Stop when every intended join has evidence, no cut fails, factual claims are checked and the final encode preserves the approved result. A review blocked by missing speech, unverified rights, unavailable listening or conflicting requirements stays explicitly open. Deliver the best verified state and the exact missing check. Do not keep adding polish after acceptance.
