# Pacing and story

Write down the change before planning the cut. For each scene mark the expectation, action, result and time the audience needs to understand it. Keep a performance-led version as your comparison.

The rules, removal tests and implementations are an editorial synthesis. Source locators distinguish teacher statements from the thread and measured examples. Uppercase values in filter fragments are parameters to replace with measured values. Remotion fragments assume existing components, assets and a common output clock. Use integer frame positions, exclusive out points and time in seconds for FFmpeg unless a unit is given.

## Separate the input, the impact and the read

For a short product film, mark the **first real input**, **confirmation**, **musical return**, **first useful result**, **one conclusion** and **next action**. Draw the sound and picture events on separate rows. A cursor press needs immediate feedback. The large payoff may follow after anticipation. Keep an instant response for a speed claim or a literal walkthrough.

- **Flat after the search.** Watch from two beats before confirmation through the first stable result. If the opening has the strongest motion and the product gets a static page, reserve the biggest scale change and the full rhythm section for the useful discovery. Test a quieter lead-in before increasing the peak.
- **Too busy after the drop.** Keep the impact. Replace several unrelated fly-bys with one expanding mask and one coordinated spread. Let the camera follow one result. Reduce secondary travel, competing sound accents and cuts first. A continuous acceleration can feel faster than four unrelated moves.
- **Too long after settling.** Measure from the first readable result to the next new fact. If only one tile matters, let peripheral motion finish while the camera begins its approach. Try borrowing a beat pair from the idle display for a word that changes the premise or a reaction. Restore time if the conclusion becomes hard to retell.
- **Every other beat feels empty.** Count completed changes, including connector travel. If a line draws on one beat and the node arrives on the next, the viewer sees half as many steps. Start the stroke early so a complete new tier lands on each designated note. Give the last, distinct accent its own event and a short settle before the exit.

Use a single event table for picture and sound. At constant frame rate, calculate each beat independently as `round((originSeconds + beatIndex * 60 / bpm) * fps)`. At 136 BPM and 30 fps this gives a mixture of 13- and 14-frame steps. Repeatedly adding 13 drifts. Schedule a key click at `round(digitFrame * sampleRate / fps)`. Keep picture comparisons in integer frames. Reserve subframe samples for continuous motion. For a musical grid, keep audio sample-accurate and choose the nearest picture frame. Check decoded timestamps when the source has variable frame rate.

After inserting a hold, distinguish events that move with it from events anchored to an earlier cue. In the [approved cut](efirma.md), four notes moved by 13 frames and the search and everything downstream moved by 32. The two added dots stayed put. Check the first and last digit, the impact, the alert and the tail after every ripple.

## 01 · Compress work without losing the object

**Rule** — Remove repeated labor. Preserve the beginning of intent, the decisive change and the consequence. Give every angle a shared object or a continuous hand path.

**Why** — The viewer can infer omitted time if the cup, tool or pointer retains identity. Without the anchor a time jump looks like a different task. Showing every repetition makes the audience wait for information they already have.

**Skip** — Keep repetition when effort, instruction, accumulating damage, comic escalation or an audit trail is the point. Do not remove a prerequisite or imply a product performed an omitted manual step.

**Detect** — Describe each shot with a verb and an object. Circle repeated pairs that show no new state. Compare the last grasp with the next grip, fill level, dominant hand and movement direction. Hide titles and check whether you can reconstruct the order.

**Do** — Mark a reach, acquisition, pour and payoff. Rough in equal spans as a diagnostic, then shorten repeated phases and protect the final result. For each insert use FFmpeg `trim=start_frame=IN:end_frame=OUT,setpts=PTS-STARTPTS` with source frame ordinals and exclusive OUT. Normalize geometry and clock, then join the prepared video pads with `concat=n=N:v=1:a=0`. Carry a separate room bed and align object contact once. Restore a missing intermediate state before adding a transition. For a series, choose one change of state per chapter and audition music against the transitions between chapters. Find natural breaks before committing to the shot list. A shorter bridge is useful only if it preserves what physically changed.

**Cite** — [01 · 00:43 · The Power of Simple Editing / Andrew](https://youtube.com/watch?v=pdLEHfkwgV8&t=43s). 43–55 s · equal lengths and connected action. At 121–145 s select music for tempo and natural dips before shooting. At 177–190 s lighting, practicals and colored objects give the grade something to work with. At 274–289 s group sequences by story chapter.

**Check against the example** — The view starting at 55 s shows cupboard, patterned mug, overhead pour and sip. At 55.389 s the presenter yields to a hand at the cupboard. At 57.558 s the mug becomes the link into drinking. The edit at 58.600 s releases to the presenter. Keeping the rim and grip makes the jumps intelligible.

## 02 · Back-time the move from the accent

**Rule** — Mark the accent on the visible impact, expression, landing or stop. Start the incoming shot early enough to show preparation.

**Why** — The cut introduces a prediction. A desk hit, eyebrow lift or stop fulfills it. Cutting at the accent when the action still needs travel makes the visible result late.

**Skip** — A hard graphic substitution, interruption or instant reveal can use the cut itself as the impact. Do not force speech, an unrepeatable performance or irregular music onto a global grid.

**Detect** — Mark the first frame of contact, subtract the measured beat time and compare the sign with the intended emphasis. If the scene boundary is exact but contact lags, correct the entrance. Verify the beat locally against repeated accents, especially if the recording is narration over a demo.

**Do** — In Remotion use `const lead = contactFrame - sourceIn` at matched frame rates, then `<Sequence from={accentFrame - lead}><OffthreadVideo src={src} trimBefore={sourceIn} muted /></Sequence>`. Supply enough pre-roll and bound the sequence to the intended out. At different rates convert elapsed source time to output frames first. If the resulting entry collides with proof, slip the source or pick a later accent. Keep music independent. Lay out large and quiet moments before matching individual beats. A faster cutting rate, faster internal movement and denser sound all increase perceived pace. Reduce them independently to find which one prevents the release. Test a freeze only where the story can pause.

**Cite** — [02 · 08:49 · Five Editing Secrets for Storytelling / Tim Runia](https://youtube.com/watch?v=dhpazqW_OaU&t=529s). 93–125 s · build an audio-first hook to expose missing shots. 193–231 s · pace depends on shot duration, movement and sound. 384–395 s · assemble before local detail. 499–551 s · action can carry the beat, a sound can carry the cut. 573–635 s · use motivated contrast or a freeze to interrupt predictability. 279–298 s · separate a peak, release and neutral section. 701–709 s · challenge attachment to unused footage.

**Check against the example** — The view starting at 543 s and pairs show the presenter cutting to a laptop performance and back. The laptop insert at 544.080 s has an estimated beat 184 ms later and onset 45 ms later. The return at 544.720 s precedes an estimated beat by 55 ms. Neither number proves the exact eyebrow accent. Compare the local performance, not the narrator's global tempo.

## 03 · Earn a comic interruption

**Rule** — Establish a repeatable pattern of framing, syntax or shot length. Break the expected answer with a human hesitation, correction or held reaction. Resume the pattern after comprehension.

**Why** — A viewer must predict the ordinary next item before a deviation is funny. Shortening an embarrassed self-correction into fluent narration removes the joke. Advertising it with an early sting can spoil the surprise.

**Skip** — Skip a manufactured pause if the joke is the speed of interruption. Keep discomfort if it belongs to the performance. Avoid using reaction shots to create a response that never occurred.

**Detect** — Mark the starts of neighboring list items and handoffs between shots. Watch the setup with captions hidden, then check whether the caption, next angle or effect supplies the answer early. Compare the same sequence with the deviation removed.

**Do** — In Remotion place the repeated elements with `from={start + index * cadence}`. At the interruption replace the predicted boundary with `from={reactionEnd}` determined from the face or completed correction. Keep real room sound through the extra time. Cue the caption by spoken phrase. For static typography only, extend a frame with `tpad=stop_mode=clone:stop_duration=HOLD`. Keep a live reaction moving. For planned dialogue, record the intended cadence before drawing the shot list. Leave room for a different performance. For an unscripted exchange, align by the actual syllables. Keep caption timing in step with the correction so a reader cannot discover the joke early.

**Cite** — [03 · 02:17 · How to Edit Like a God / Sleepy Charlie](https://youtube.com/watch?v=D6N_0QChktI&t=137s). 135–144 s introduces the room inventory. 159–169 s moves from named turtles into an uncertain clothing classification. 320–352 s puts scripting, shot listing and narration before filming for lip sync. 369–376 s organizes pace and sound before finishing.

**Check against the example** — The view starting at 163 s shows a turtle, a whip, a sustained pile of clothes, then posters and the room. The wide tonal change into the question card at 140.349 s resets the list. The correction plays over an almost unchanged image. A hard-cut search alone misses the important hold.

## 04 · Restore the pause that changes meaning

**Rule** — Make a tight comparison version. Restore silence, breath, posture or the listener's face when compression changes certainty, loss, consent, irony or resolve.

**Why** — A word can say one thing while the delay before it reveals another. Removing that delay can make a difficult admission sound rehearsed. A shaky sustained shot can preserve presence better than polished coverage.

**Skip** — Remove dead setup, duplicate thinking or a technical delay when neither performance nor information changes. Preserve genuine uncertainty and any required reading time.

**Detect** — Compare the transcript with word endings, silence candidates and the held face. Watch both versions with the next line included. Name the emotional inference in each. If they differ, the gap carries story. A speech pause may contain wind, movement or music.

**Do** — Cut only the empty middle of a copied interval. Use `atrim=end=LEFT,asetpts=PTS-STARTPTS` and `atrim=start=RIGHT,asetpts=PTS-STARTPTS` on separate branches. Fill the chosen duration with matching room tone or keep the original breath. Join clean ambience with `acrossfade=d=OVERLAP`, compensating for overlap in picture duration. Protect consonants, mouth closure and the first recovery gesture.

**Cite** — [04 · 08:40 · How I Know When to Cut / Tommy DeWitt](https://youtube.com/watch?v=o1kDjW1xXSQ&t=520s). 185–205 s · eye trace and movement hide joins. 260–269 s · physical sounds can establish rhythm. 465–493 s · changing the intercut order changes the story. 520–553 s · pauses, shake and real-time reaction convey disappointment and pride. The removal comparison is the thread's exercise. 55–99 s · reverse the direction of the incoming runner to test motion continuity.

**Check against the example** — The view starting at 519 s shows the trail giving way to a dark figure and a long reaction. Between 521.229 and 535.744 s there is no further threshold crossing. Only a brief absolute quiet interval at 531.179937–531.370125 s appears there. The spoken delay is much longer than the silence detector suggests. A separate controlled example in the same tutorial cuts from a dog in the woods to dog and runner at a lake at 66.400 s (frame 1592). Both move right and the bright harness persists. Before and after read −21.76 dBFS with the nearest onset 9 ms late. The flipped comparison at 90.382 s (frame 2167) sends the runner left, despite an equally close onset only 2 ms late. The fault is direction.

## 05 · Let the demonstration create its next problem

**Rule** — Show a successful action that naturally creates the next need. Carry its consequence into the next control and show the changed result before leaving.

**Why** — A viewer who experiences the problem can predict what the next feature is for. Remove the intermediate difficulty and a solution becomes another menu item. Remove the visible result and the claim has no proof.

**Skip** — Use separate chapters if the features solve unrelated jobs. Do not stage a failure the product does not have or turn up real playback to make a point.

**Detect** — Hide the narration at each feature boundary and complete the sentence ‘Because that just happened, I need …’. Point to the onscreen evidence before and after the control. If viewers must read a label to understand why, repair the setup.

**Do** — Let the song continue across the demonstration. Show that the user considers it loud, then the command and visible level change. Put automation on the music bus only, e.g. `volume='if(lt(t,COMMAND),BEFORE,AFTER)':eval=frame` with command time and two monitored linear gains. Smooth the change over the real response and retain a readable state. Use an actual recorded response or a clearly labelled illustration. Never speed through unexplained real latency. Test the opening once without the soundtrack. Show the problem and result before the feed can strip away their context. A voice-driven product may need command captions and a visible response indicator. For a live talk, retain the presenter's reaction if it supplies the motivation. Evaluate the intended next action separately from view count.

**Cite** — [05 · 33:21 · How to Make Launch Videos / Y Combinator](https://youtube.com/watch?v=v12aSIZIXUs&t=2001s). 2001–2034 s is the channel and muted-demo discussion. The example actually starts at 2142.70 s. Playback request at 2145.16 s, loudness complaint at 2157.38 s, lower command at 2158.68 s, response at 2162.54 s. At 2197–2208 s the founder ties it to a personal use case. At 2225–2252 s the speakers distinguish narrative beats from picture cuts. 344–351 s · judge the channel by users acquired. 671–676 s · use the first 10 seconds to establish what is happening and why it matters.

**Check against the example** — At 2000.999 s the interview continues. The transition at 2142.557 s brings in the demo. There is no threshold hit between the request and response. The speaker and the change in task supply the rhythm. The stated percentage is a UI value, not a measured gain change. The clip runs from a studio two-shot into an inset desktop demonstration and continues through the request. The next detected changes at 2174.881 and 2175.715 s coincide with the dashboard transition.
