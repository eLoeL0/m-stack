# Motion and focus

Track a point, an outline and the direction of change. Pause before and after the join. Where an effect obscures the cut, inspect the clean plates too. Use motion to guide the next read, then let it stop.

The rules, removal tests and implementations are an editorial synthesis. Source locators distinguish teacher statements from the thread and measured examples. Uppercase values in filter fragments are parameters to replace with measured values. Remotion fragments assume existing components, assets and a common output clock. Use integer frame positions, exclusive out points and time in seconds for FFmpeg unless a unit is given.

## Build the move in the chosen medium

**Fully 2D stays flat from sketch to master.** Build from silhouettes, paths, type, graphic masks, planar translation, rotation, scale and changes in framing. Keep type and line weights optically stable. Use grouping, timing and contrast to separate subjects. Skip depth planes, perspective, fake lens defocus, camera parallax and 3D imports even in transitions. A cinematic one-shot can be a continuous path across a flat drawing.

If medium is open, choose the simplest form that makes the key change legible. Graphic people often need only a readable gesture or face. Stiff or generic crowd motion can pull attention from the proof. Try a flatter treatment before investing in detailed humans or environments. When the brief permits 3D, use real geometry where a change of viewing angle reveals something useful. Test scale, silhouette, contact shadows, lighting, texture resolution, antialiasing and the hardest moving angle at delivery size. For reflective material, tie highlights to the changing surface normal and light. For bending objects, deform a subdivided surface along a constrained arc. Keep essential type crisp on a separate surface. If a requested 3D look fails that test, improve it or surface the trade-off before changing direction.

### Reusable parts

Build timing and geometry once, then vary subject and artwork. See the [flat example](../scripts/animatic.py) for drawing and timing primitives.

| Part | Inputs | How to test |
|---|---|---|
| Travelling anchor | One parent coordinate system, departure and arrival poses, start and contact times | At the seam check centre, size, rotation, silhouette and velocity in output pixels. A shared point alone can still produce a jerk. |
| Staggered reveal | Ordered elements, arrival times, preparation and settling times | Each intended accent completes a comparable unit. Let many marks form one wave. Keep the read area clear. |
| Button to evidence | Pressed point, immediate acknowledgement, mask bounds and next subject | Grow the new image from the action's position, even off centre. Remove the pointer when the product has responded. |
| Trace and resolve | Source and destination points, path length, onset, arrival, soft fade at both ends | Two paths can converge in one result. Progress along path distance. Avoid a sudden detached light at the start. |
| Reprise | Same geometry or timing plus one changed fact | Register the anchor exactly on the return. Check that the viewer can say how its meaning changed. |

Use an absolute-time pose function. To join a moving A to a moving B, take each endpoint's velocity in output pixels per second. For each axis use cubic Bézier controls `A`, `A + vA * duration / 3`, `B - vB * duration / 3`, `B` with linear normalized time. Check the entire path for overshoot. Easing time a second time can cancel the matched velocity. If both endpoints rest, a smoothstep works. For a moving camera, measure in projected screen space after camera transforms. An intentional hard cut on a clue can be stronger than a forced morph.

For a jump, use a grounded anticipation, a parabolic flight `height * 4*u*(1-u)` at normalized time `u`, then contact and a smaller settling response. Anchor squash at the contact edge. Keep area roughly constant by trading height for width. Let travel determine force. Apply a short shake only when a visible collision warrants it. Give the consequence a real causal order.

For fast movement in a finished render, try averaging poses sampled across a fraction of a frame. For sample `j` of `N`, use `t + ((j + 0.5) / N - 0.5) * shutter / fps`, clipped to the shot. Compare against a sharp frame. Keep the same data, glyphs and count throughout a sample batch. Separate crisp labels if they smear. Seed procedural detail once and test redrawing the same frame after seeking. Skip costly sampling during story selection.

## Make one object do two jobs

For a designed product transition, finish “The viewer just acted on ___, so it becomes ___.” Prefer a shape that already sits under the eye. In the [eFirma example](efirma.md), a person's head becomes Search, the shoulders become the input, the chosen company opens Follow, the confirmed pill becomes the phone's camera island, and the alert icon supplies the first brand frame. Each change advances the same task.

1. Plot the outgoing feature's centre, dimensions, tangent and corner radii and the incoming feature's final geometry. Put both in one parent coordinate system. Animate one path and size curve. Fade the old detail inside the moving silhouette and reveal the new detail once it fits. Grow the destination around the anchor. In Remotion, drive the position, clip path and contents from the same frame and progress value.
2. Open a masked scene at the actual pressed point. If the origin is on the right, let its leading edge sweep left. Move the centre toward the destination as the radius grows. A mask can uncover a different background without a glowing ring. Keep the next subject clear of the headline, cursor and wordmark throughout.
3. Hide decoration, sound and blur. Scrub the frames just before, during and after the handoff. A second outline, duplicated press, loss of centre, reversal, impossible functional link or orphaned element calls for a geometry or story fix. Use a straight cut when the objects have no meaningful connection.

### Plan the whole chain backwards

For a short brand film, start with the shape of the logo and go back to frame one. Name the simplest shape in the mark, for example a circle, a bar or a notch. Give that shape a different job in each scene, and let each scene start from the last thing that the eye held. Write the chain in one line before you draw: *record → play button → full screen of colour → bars → ring → full stop → logo*. In this measured 14 s film no hard cut was necessary, and the end felt planned because the viewer already knew the shape.

- Write the film on a beat grid before you draw. Give each beat one row with its time, picture and sound. The reference ran at 125 BPM for 29 beats, with the key press on beat 12, the peak on beat 20 and the logo on beat 27. Give each large change its own beat.
- Show the last shape quietly in the first three seconds. Its return is the payoff.
- Split one shape on short beats when the story says that one thing becomes many. In the reference 2 bars became 4, 8, 16, 32, 64 and 128 in 0,72 s, one split for each quarter beat, with one rising note for each split.
- Change the whole background when the idea changes. The reference used three worlds: cream, green and near black.
- For a fully 2D film keep the press, the split, the growing full stop and the repeated line, because they work in flat drawing. Draw a tilted ring as a flat circle from above.
- Give rings, ripples and bursts a visible cause, such as a press. Let them become the next scene. Remove them when they only decorate.
- Contrast quick travel with real stillness. Hold a key word for about 1,2 s with almost no movement around it.
- Keep each number and its graph on one value. Give the number a source or a sample label.

### Let a word act out its meaning

Pick the one word that can do what it says. "Press play." can be obeyed by the pointer. "On repeat." can repeat, one line for each beat. A full stop can grow until it fills the screen. Keep one entrance style for all other words, so that this word stands out. If a stranger with the sound off cannot name the action, use plain type.

### Make the turning word the largest event

Use the real font and full localized string. Measure every intermediate width, including punctuation, accents, side bearings and the maximum spring overshoot. For an evolving sentence, start with the first period already present. As each dot arrives, shift the centred line left by half the added width. Reserve room as the challenge enters. Keep cap height and baseline steady. If necessary, reduce the figure and lower the opening line. Try a short, damped pop on the new word, a reaction from the character, **then** shrink and recolour the whole line as the camera withdraws.

Scrub every frame of the insertion at delivery crop. The question mark can clip at peak scale even when both endpoint layouts fit. Check contrast through the background change. Switch text colours as the background crosses midtone instead of letting the two blends meet at grey. If a translation needs excessive squeezing, recompose before animating. Give the figure a restrained reaction, with a pivot around the mouth and one small recovery. Remove halos if they draw attention away from the words.

### Launch many cards and resolve to one

- Choose a crisp hero card and its final reading position first. In flat work, stagger supporting cards across the canvas, vary their planar angles and lower peripheral contrast. When depth is allowed, try coherent perspective, smaller distant scales and alternating mild bank. Keep essential numbers on the readable plane. Check any defocus against the smallest required text.
- Use one source point. For each delayed card set `t = max(0, seconds - launch - delay)`, `u = 1 - exp(-2.87 * t^1.32)` where ^ means power. Interpolate source to target with `u`. Add a shared sideways throw proportional to `sin(πu)` and vary the arc by destination. Reduce tilt and velocity toward rest. These are starting values from one second-based animation. Adapt travel to the score.
- While the deck settles, let a chart trace once or a pin pulse gently. Bring the chosen tile forward, straighten it and pull focus off the perimeter. Continue through its own geometry into the explanation. If a viewer starts reading all the tiles, simplify the competing detail or move into the hero sooner.
- Motion blur should describe travel. For fast moves, average several near-time samples inside the shutter interval. Inspect for doubled lettering. Keep discrete digit changes, logo cuts and settled proof out of the averaging window.

### Make connections legible

Build the minimal graph that proves the relationship. Keep a visible trunk between the parent and first fork, even at maximum node scale. During camera pullback, check every junction for overlap and reserve the edges for out-of-focus population cues. For an explicit reveal use question marks on both labels and the owner, then drive their flips from one clock. Hold only long enough to understand the shared relationship.

Measure the existing curved path by arc length. Slide a short highlight along that path with a wider soft layer behind a narrow core. Start slightly before the path and finish beyond it, with opacity `ease(0, .32, u) * (1 - ease(.68, 1, u))` using a clamped smooth step. Avoid switching an entire duplicate branch on for one beat. For a character, put the head low near the kick, lift it between beats, add a slower alternating lean and taper before leaving. Keep the torso and branch roots still. Check the head-to-shoulder gap at maximum nod.

### Change the material while the mark stays still

Use this section for the registration of the mark. For the choice of pictures use [the montage rules](ideas.md#build-a-montage-where-every-picture-needs-the-mark), because material changes alone looked random to the user.

Take the incoming icon's vector mask, counter shapes, optical centre and effective screen height after all parent transforms. Reuse that exact registration across cuts. In 2D vary flat fills, woven line patterns, negative space, raster dots and screen tiles. When depth is allowed, try a lens, reflective liquid, repeated contour extrusion or a refracted glass bevel. Keep the mark readable against every material.

Overlay an outline from the first frame across the run. Inspect centre drift, size, rotation, negative space, consecutive brightness jumps and compression at small size. Check the two joins into and out of the run. Rapid changes work here because there is one recognizable target and no new text to read. Reduce the cut rate and contrast if the result flickers, or use one continuous material change. End on clean artwork before moving to the wordmark.

## 06 · Motivate the camera

**Rule** — Let an event trigger a look. Follow the look to a cause, or pull back to reveal scale. Write what the move discovers before animating it.

**Why** — Sound opens a question, gaze locates it, and motion answers it. Start the pan prematurely and the viewer is following software instead of a person. A convincing transition can also come from a practical occlusion.

**Skip** — Skip the pan if the source is obvious, no one reacts or a fixed shot shows the relation more clearly. An intentional surprise can reverse the order. Too many identical whips erase emphasis.

**Detect** — Step through the cue, pupil or head turn, camera departure and arrival. Is the destination spatially plausible? Does the camera move before there is any reason? Inspect the camera image separately from the tutorial frame.

**Do** — Mark cueTime, lookFrame, departure and settle. Start the audio at cueTime on its own track. In Remotion interpolate `const x = interpolate(frame,[departure,settle],[fromX,toX],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})` and translate the larger plate by `-x`. Constrain travel to spare image width. Begin after the first directional commitment, settle before reading. Use an unforced straight cut as the control version.

**Cite** — [06 · 01:05 · Why Your Video Transitions Fail / Herman Huang](https://youtube.com/watch?v=FZS0olGLPIw&t=65s). 64–97 s contrasts decoration with a meaningful camera direction. 132–147 s suggests pushing through a foreground object or pulling back to reveal. 216–250 s argues for restraint. The ordered cue and glance are the thread interpretation.

**Check against the example** — The view starting at 68 s shows stylized changes on the monitor, a darker display, the observer's face turning and a fast move toward a phone. At 68.986 s a screen change has its nearest onset 302 ms later. That is not proof of an early phone cue. Identify the actual cue before asserting a J-cut. In the view starting at 72 s at 12 fps the seated viewer turns at about 73.83 s, motion blur follows near 74.00 s and the phone settles near 74.67 s. Candidate onsets at 73.700 and 73.874 s straddle the glance. Only the earlier event could motivate it.

## 07 · Register the shape before stylizing

**Rule** — Use a named guide for center, diameter and rotation. Match the opening and closing moving shots to it and align every insert before judging speed.

**Why** — The eye can stay on the circle as the surroundings change. Equal duration cannot compensate for a jumping rim. Misregistration at the entrance and exit makes even a smooth middle feel pasted on.

**Skip** — Skip the lock when disorientation or the changing size is meaningful. Do not stretch an ellipse into a circle if the perspective sells the scene.

**Detect** — Overlay the outgoing and incoming frames as a difference image. Check center and opposite edges. A ring means size drift. A double contour on one side suggests position or rotation error. Include both live-action handles in the check.

**Do** — Use `scaleFactor = guideDiameter / sourceDiameter` and `offset = guideCenter - scaleFactor * sourceCenter` per axis with top-left transform origin. In Remotion apply `translate(Xpx,Ypx) scale(S)` to each plate. Test the teacher's roughly 4-frame stills. For a rough edge only, place a 1-frame duplicate above the preceding still with an inverted circular matte. Rotate the assembled group, not each subject. Compare the clean version first. Capture excess border for rotation. Compare the nearest and farthest edges against the guide, then inspect the corners at maximum rotation. If the corners open, switch to a wider source or reduce the turn. Fixing by enlarging one insert changes the perceived diameter.

**Cite** — [07 · 03:04 · The Perfect Match Cut Transition / Karl Shakur](https://youtube.com/watch?v=CWb6ldBOhNE&t=184s). 167–194 s · use the reference dot and match the entering and leaving tire. 201–230 s · roughly 4 frames per still, 1-frame duplicates, inverted matte and nested rotation. 323–386 s · vary the idea, such as a new viewpoint, instead of duplicating a composition. 94–103 s · shoot square and wide. 123–145 s · balance plates and align them against a common center.

**Check against the example** — The view starting at 203 s alternates the presenter and a layout with circular subjects. The dark program monitor, multiple stills and the return to a live shot distinguish construction footage from the intended montage. At 184.017 s the red guide covers the wheel in the preview. At 185.811 s the presenter returns, carrying the explanation out of the graphic.

## 08 · Carry velocity across the seam

**Rule** — Match apparent movement through the join. Spend the deceleration where a title must be read. Use the same tracked edge, not the nominal playback percentage, on both sides.

**Why** — A fast move easing to rest at the end of A and accelerating again in B looks like a hitch. If the title moves at maximum speed, the viewer spends the read chasing it.

**Skip** — Use a hard stop when impact is the event. Do not retime speech, visible lip sync or a precision demo just to preserve travel. If footage runs out, cut to a settled angle.

**Detect** — Plot normalized displacement per elapsed second for successive frames. Inspect the slope before and after the boundary. A sudden zero followed by a spike suggests duplicated easing. Check edges for optical-flow ghosts and time the stable reading interval separately.

**Do** — For a linear segment use `settb=AVTB,setpts=(PTS-STARTPTS)/RATE,fps=OUTPUT_FPS`. For a ramp in Remotion compute `sourceTime[f] = sourceTime[f-1] + speed[f] / fps` and sample predecoded frames at that timestamp. Initialize at the source in point. Match the outgoing velocity by adjusting incoming speed using the ratio of apparent speeds. Interpolate speed toward the reading rate only after the join. Clamp to available handles. Render and check actual pixel movement, especially on repeated frames.

**Cite** — [08 · 02:52 · Flow Editing in After Effects / HOBO Ae](https://youtube.com/watch?v=rLU8DswsFwc&t=172s). No reliable spoken explanation in the English captions. The time-remapping interpretation is from screen evidence and the thread. Do not turn the source's graph into an invented easing preset.

**Check against the example** — The side-view car sits above a time-remap graph at 172 s. Across the graph's approximate horizontal range x=359 to 742, the bright line rises from y≈441 to 362. Sampling near one tenth, halfway and nine tenths gives normalized source progress about 0.20, 0.39 and 0.73. The steep entrance, shallow middle and steep exit imply a fast–slow–fast passage. This is a pixel estimate of the visible value curve, not recovered keyframes or the separate preset panel. The thread adds the title-reading recommendation. At the 172.000 s probe the car stays in view, with the nearest mix onset 48 ms later. A hit at 223.700 s coincides with a menu appearing over the same forest view and an onset 1 ms later. Even a close sound match can be an editor interface change.

## 09 · Let the subject survive the flash

**Rule** — Motivate the light. Ramp exposure locally toward a short off-white veil, leaving a contour of the face at its brightest. Recover a readable destination immediately.

**Why** — The face anchors the viewer through the peak. Removing the underlying image produces a blank card. A pre-rise and recovery suggest light acting on a physical surface.

**Skip** — Omit flashes for sensitive audiences, unknown safety constraints, dense flashing material, critical text or an unmotivated transition. A straight cut with a sound bridge can convey the same accent.

**Detect** — Step through the peak and both neighbors. Inspect the outline, eyes, highlight detail and flash source. If all facial contrast vanishes, lower the overlay. Check the rendered sequence for repeated bursts and apply the required delivery safety review.

**Do** — For an approved isolated treatment, put an off-white AbsoluteFill above the outgoing and incoming pictures. In Remotion use `opacity: interpolate(frame,[peak-1,peak,peak+1],[0,0.8,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})`. The source suggests roughly 80–90% at the peak. Reduce or remove it if the image disappears. Try an optional exclusion layer on the final outgoing frame separately. Align any short effect to the light, then test without it. For a mechanical transition audition a short tick at peak brightness and a softer build before it. Mute each layer in turn. Keep the accent only if it adds information about the trigger or the release.

**Cite** — [09 · 04:08 · My Favourite Transition Is Stupidly Simple / aaronWORLDD](https://youtube.com/watch?v=XWalJh17XPQ&t=248s). 115–197 s · split the outgoing end and progressively raise exposure. 215–277 s · off-white solid across the join, zero to 80–90% then zero on neighboring frames. 295–357 s · optional single-frame exclusion or difference treatment. 429–456 s · animate blur, and 509–598 s · cue the transition with sound.

**Check against the example** — At 247.998 s the editor is selecting color. At 352.018 s the preview expands to a dark face. Between 353.895 and 354.646 s several scene hits belong to one treatment. In particular at 353.979 s a pale veil still contains a visible facial outline before a darker face returns. Both adjacent RMS windows read the analyzer floor, −120 dBFS. The nearby attack more than a second away cannot prove a synced flash sound. Sound is discussed separately later.

## 10 · Prove the before and after are one object

**Rule** — Lock viewpoint, scale, silhouette and invariant landmarks before changing state. Separate displaced pieces from the chassis that should remain fixed.

**Why** — A repair reads as a transformation when the viewer can track a stable object. A changed lens, axle span or roofline suggests replacement.

**Skip** — Do not force a geometrically false match for a redesign. Use an explicit comparison, label changed parts or show an intermediate step when viewpoint must change.

**Detect** — Overlay before and after with `blend=all_mode=difference` on equal-size frames. Mask intentional changes when judging residuals. Inspect wheelbase, chassis corners, horizon and contact shadow. If one aligns while the rest diverge, translation is insufficient.

**Do** — Choose corresponding chassis points. Derive scale from the distance ratio, rotation from the angle difference and translation from the first aligned point. Apply these to a common parent with CSS transform origin at the anchor. Animate only the changed pieces. Reject incompatible source poses. For a tactile delivery, test `fps=12` within the stated 12–18 fps treatment on the art layer, keeping live labels on the delivery clock. Make an approval strip with start, most-displaced pose and final state. A fast generated transition can conceal a changed wheel count. Replace the intermediate layer or stage separate reveals when interpolation invents geometry.

**Cite** — [10 · 05:16 · Motion Graphics With Claude / Creative Mind new journey](https://youtube.com/watch?v=tsGB-DIwZbo&t=316s). 298–350 s · prepare palette, ask for a true side view and local halftone, displace wheels, then make the same car new as a reference. 473–491 s · discard the unreliable drift. 502–529 s · posterize to 12–18 fps, animate paper or cloth texture and hide edge seams. Hindi translation replaced an unreliable English-only pass. 250–264 s · time the selected range and divide the animation into actions before generation.

**Check against the example** — At 326.952 s the presenter yields to the red car reference. The nearest mixed onset leads by 27 ms. In the view starting at 326 s the first enlarged version shows the far wheel and a diagonal nose. The revised version faces squarely sideways. The comparison stack then shows displaced wheels followed by a repaired state. At 337.462 s the viewer closes back to the stack, with the nearest onset 28 ms after the boundary. The thread’s outline test concerns the car plates, not those switches between windows.

## 11 · Direct attention by subtraction

**Rule** — Establish exposure and contrast, then reduce competing colors before elevating the target. Preserve skin, state indicators and neighboring brand colors.

**Why** — Color works relative to its surroundings. Boosting everything erases hierarchy. A restrained field gives a small accent a clear job.

**Skip** — Leave color alone when lighting already guides attention or the audience must compare equally important coded states. Never rely on color alone for meaning.

**Detect** — Inspect a small color pair, then run `format=gray`. If the wrong sign remains brightest, repair luminance or framing. If only color disrupts the handoff, isolate the competing hue. Inspect skin and highlight clipping across adjacent shots.

**Do** — Split the original into a protected foreground and a restrained field. Apply `eq=saturation=S` with S below unity to the field, then `[field][original][mask]maskedmerge` using a tracked, feathered light mask over the subject. Match dimensions, color space and time bases. For hue-based isolation, sample multiple frames and protect similar skin tones. Recheck after compression. Sample a target and a neutral or competing patch before and after the adjustment at unchanged geometry. If both shift equally, revisit isolation. Apply grain after this test. Protect the detail-bearing tonal range and judge grain at the actual release scale.

**Cite** — [11 · 03:06 · How to Color Grade Like a Pro / Andrew](https://youtube.com/watch?v=RNwucCAbc-Q&t=186s). 168–219 s · balance lift, gamma and shadows, lower overall color boost and isolate a hue with hue-versus-saturation. 244–296 s · tune grain for viewing scale and reduce it in detail-bearing midtones. 312–333 s · check timeline interpretation and white balance. 219–228 s · raise the red range while leaving surrounding colors subdued.

**Check against the example** — At 185.986 s the chart and presenter remain continuous. At 195.962 s the chart gives way to example footage and at 206.273 s the crane yields to the chart, with a mix attack 36 ms later. In the view starting at 215 s, compare the matching views near 219 and 227 s. Average RGB in the red square changes from (121,70,62) to (126,66,58). A blue control changes from (64,87,106) to (61,87,106). This demonstrates greater red separation on a compressed preview. It does not disclose a colorist's exact controls.
