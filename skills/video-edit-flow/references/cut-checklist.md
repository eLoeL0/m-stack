# At each join

**Identify the job first.** Write the incoming question and outgoing answer in plain words. Does this edit advance action, reveal information, change an emotion, establish a relationship or intentionally withhold an answer? Is the claim true after the trim? If the edit changes who said what, cause and effect, or the meaning of hesitation, repair the story first. An imperfect truthful reaction may be the best shot.

Use the last readable pose in A, the actual last frame of A, the first frame of B and B's first readable pose. If blur covers a join, compare both underlying clean poses too. An effect can hide the failure from a detector.

## Eye trace

- Point to the focal feature using normalized screen coordinates `(x / width, y / height)`. Name the feature precisely, e.g. pupil, cursor tip, leading wheel, decimal point. Also identify the strongest competitor.
- Decide whether the eye should remain, follow a vector or deliberately search. Compare the projected outgoing target with the first recognizable incoming target. A matching center with a different scale or tilt may still jump.
- If the subject disappears, identify who inherits attention. A gaze can hand off to its object, a round stamp to an avatar, an unanswered line to a reaction. For a surprise, hold the new target long enough to acquire.
- Try a slip or different take before a crop. Then translate and scale around the feature. Retest the delivery crop, eyeline, subtitles and edges.

## Motion match

- Mark preparation, acceleration, contact, recovery and rest. Annotate the phase on either side. Match the same phase without playing contact twice. If a direction changes, show the pivot, a neutral angle or a response that motivates it.
- Track a point across successive frames. Divide normalized displacement by elapsed PTS. Compare direction, magnitude, apparent size and camera movement independently. An expanding object can have a stationary center. Track its edge too.
- Diagnose a stall by locating a flat displacement immediately before or after a fast join. Trim easing away from the seam. For a title, move the flat part into the reading interval. For a deliberate stop, identify the punctuation that buys it.
- Test without motion blur. If geometry fails, fix the cut or source. Skip interpolation across a cut, missing limb or new glyph.

## Sound lead

- Name the sound's owner, physical origin, intended direction and destination. Should B be heard over A, A decay into B, a shared event span both, or the transition reset? Check the first intelligible word separately from the loudest syllable.
- Inspect an isolated track where available and the sum. Mark onset, crest, tail and quiet. Compare them with the picture event. A negative onset offset can belong to outgoing speech. A long negative offset may mean there was no nearby attack.
- Slip audio alone if the picture is right. Keep room tone under a shortened pause. If a bridge lies about location or chronology, limit it to a clearly subjective cue or remove it.

## Beat

- Pick a meaningful accent by listening or checking a repeated pattern against waveform and source music. Identify what should hit it. A hand entering frame and the hand striking the desk are different events.
- Use `shotStart = desiredImpactTime − (sourceImpactTime − sourceInTime) / playbackRate` for constant speed. For a ramp, locate the output frame whose mapped source time reaches the impact. Check with actual output PTS after rounding.
- Change the in point only if the action still has a readable approach. Otherwise use another accent, extend the preceding shot, change the music edit or let the motion float. If every join follows the same grid, move a low-priority cut off it and keep the hero accent.

## Pause

- Compare a tightened copy with the original. Can a first-time viewer tell whether the speaker is certain, reluctant, amused or devastated? Can the viewer complete the line or read the state? Check the breath and listener as well as the words.
- Restore enough of the reaction to preserve the intended inference. Let the ear rest before a reveal. Do not equate low waveform energy with empty time. Check the end of the last word, held expression and next onset independently.

## Color focus

- Shrink the pair to placement size. Blink between color and grayscale. Describe what attracts attention first and what should. Inspect skin, highlights, competing hues and moving replacement text.
- Fix luminance hierarchy and distracting motion first. Suppress competing hues selectively. Preserve brand, warnings and state distinctions using non-color cues too. Compare neighboring shots again after converting to delivery color space.

## Record the verdict

For motion graphics, include joins **inside** a shot. Freeze the largest intermediate text bounds, the first fully drawn fork, the closest approach to another object, the frame a mask changes owner and each logo variation. Check the moving edge as well as the centre. Listen for an alert arriving before its actual cause. Use the [product example](efirma.md) when a scene detector reports no cut at an important event.

Mark each obligation keep, repair, intentionally exempt with reason, or unverified. A single failed story or readability obligation outweighs a row of good matches. Use [the review loop](review-loop.md) to track the repair through an actual render.
