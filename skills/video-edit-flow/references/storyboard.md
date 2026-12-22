# A playable storyboard before polish

A mockup answers “Is this the story and does the turn land?” Give the viewer enough to feel the timing while the idea is still inexpensive to replace. For a requested excerpt, sketch that passage with its lead-in and exit. For a new film, play the whole arc.

## Design the reveal first

Run the [idea pass](ideas.md#the-idea-pass) on steps 2 to 5 below. Draw only what is on the idea board.

1. **Recover the constraints.** Capture the last agreed medium, format, duration ceiling, audience, tone, claims, required assets, audio limits, locked scenes and requested stage. Honour the chosen scope. An inspiration clip gives clues about rhythm or craft. Do not copy its subject, environment, palette, timing or props by default.
2. **Choose a specific doubt.** Write what the viewer first believes, what can change their mind and what they can do afterwards. Try a question, a misleading first impression or a striking consequence. Earn the answer with something the product can actually do. Avoid an interchangeable boast followed by a list of screens.
3. **Plant a visual clue.** Work backwards from the last shot. Revisit the first object or framing with a different meaning. A second reading, joke or contrast works when the last image makes it obvious. Check wordplay in the target language and find a different device when it fails in translation.
4. **Map the change of pace.** Decide which idea needs snapshots, which needs a continuous view and where a pause is doing the storytelling. One strong approach is a sequence of increasingly short clues, a break, then a single connected move through the evidence. A music-led film can invert that order. Leave room for the conclusion. Avoid spending the final reaction early.
5. **Convert the pitch into events.** Keep one editable row per beat of the story. Record time in output seconds or frames, exact copy, what changes, the object followed into the next state, the sound or intended silence, first readable moment, and what the viewer now knows. Carry user-selected music landmarks through trims. Protect a meaningful final note or cut to quiet by timing backwards from it.

A useful test for an animated feature tour is to complete “Because this changed, the next thing we can see is ___.” If adjacent features have no causal relationship, remove one, make it supporting context or connect them through the same subject. When the user asks for more room to show a capability, add a real input and a visible result before adding hold time. Observe the runtime ceiling.

## Draw just enough

- Use the target aspect and timing. For a fast H.264 preview in 4:2:0 use even dimensions, for example 960 × 540 or 540 × 960. Use large readable words, purposeful line drawings, strong value contrast and a restrained palette. Make frame one meaningful. Represent the actual subject, gesture or comparison even if only by an outline. Blank cards saying “feature here” cannot test the story.
- Keep the lead action, proof, scale changes, end read and sound landmarks. Sketch a transition if a viewer needs it to understand how two shots connect. Otherwise a plain cut is enough. Use temporary icons, silhouettes, simple environments and planar moves. Defer expensive assets, lifelike characters, complex lighting, motion blur, particle detail and final mastering.
- Honour spatial instructions even in the sketch. Keep a typed word inside its writing surface. Check where the caret begins, what the pointer touches and which words already exist. Frame the scene from the requested vantage and leave enough margin for the surrounding context. Simplify people to clear poses or omit them when the action reads without them.
- Use honest example states and label simulated data when warranted. Never place a real person or business under fictitious suspicion. Track what must be verified, replaced or licensed before release.
- Include the chosen cue or a permitted timing substitute when music drives the edit. Preserve requested music-free passages. Let a few plausible room or action sounds establish place and contrast. Mark a missing track as an open sound decision. For silent work use visible timing alone.

### Fast starting point

The [editable 2D example](../scripts/animatic.py) includes an original miniature score, a recurring subject, a setup, a shared result and a hold. Use its drawing and timing functions in a project copy, or use the existing editor. The example's story, colours, frame shape, language and tempo are disposable. Design around the actual brief. Never deliver the bundled example as the user's new film.

With Python 3.10+, Pillow 11+ (for `ImageDraw.circle`), NumPy and FFmpeg with libx264 and AAC, set `SKILL` to the skill folder, `WORK` to a writable project scratch folder and `FONT` to an available font file that covers the copy.

```sh
python "$SKILL/scripts/animatic.py" "$WORK/sketch.mp4" --font "$FONT"
```

For a different story, copy `animatic.py` and `checks.py` together to the project. Replace the event map, drawings and score there. Keep a single source of timings across picture, music and revisions. Use [the scoring procedure](sound-design.md#score-the-sentence) for custom phrasing.

## Divide independent work

For substantial parallel work, load the available teamwork skill using the host's supported mechanism. If unavailable, use native subagents where allowed. Respect a solo request. Keep small, local fixes with the lead. Do not start a team merely to operate a tool.

- **Lead** sets one story, chosen medium, output clock, cue map, reference frame, copy, asset rules, transition handoffs and a list of protected moments. The same 2D or no-voice constraint goes into every brief. Give separate output paths and a precise acceptance test. Keep shared timeline edits with one owner.
- **While sketching**, suitable parallel work includes two separate idea passes on the same brief, where the lead bans every idea that both bring. It also includes checking the factual product path, sourcing a few usable music or sound options with recording rights and accent times, or testing the hardest transition as a cheap excerpt. Do not commission several finished films to decide on one sound.
- **After approval**, split only genuinely independent sections. Exchange entry and exit poses, scale, baseline, motion direction, velocity, timing handles, type and audio tails. Match a common sample before fanning out. Compare the joined output in motion. A good isolated shot can still fail at the seam.
- **Review** independently where useful. Ask what the viewer understood, where the eye was lost, what drifted from the brief and which single change would repair it. The lead checks the evidence and owns final acceptance.

## Show the decision

Watch at normal speed and muted. For the sketch check opening readability, cause and effect, real duration, musical entrance and exit, whether the change in pace is felt, legibility of the key fact and the ending. Correct distracting mistakes. Reserve finishing notes for production. If unable to hear or render, say exactly what was verified. Supply a timed board and editable material when blocked, and identify any missing playback check.

Show the playable sketch first, with the chosen ideas from the idea board in plain words, a short statement of the premise, a few timecoded turning points if helpful and one clear next decision. Name temporary sound, unresolved factual claims or rights. A still strip can help scanning. For a song choice, match playback levels and hold picture constant where the musical grids allow. For an end sound, show short labeled alternatives with the same lead-in, picture and tail. Explain any unavoidable timing difference.

**Stay in the requested stage.** A compliment, song pick or minor timing note protects that element. It does not by itself approve production. Re-render a revised sketch when the premise, pacing, proof or ending changes. If a direction is already approved, use that approval without asking again. If the user expressly requests a continuous build, run the sketch check internally and proceed.

## How to read a revision

| Feedback signal | Response |
|---|---|
| “Plain”, “similar”, “less inspired than the reference” | The ideas are the problem and not the finish. [Run the pass again](ideas.md#when-the-user-says-plain-similar-or-not-inspired) and show a complete new set. |
| The premise feels generic but a particular beat works | Keep that beat, find the more interesting mistaken assumption, and let the feature overturn it. Reuse the rhythm selectively. |
| A phrase describes the energy of an entrance | Translate the musical intention first. A metaphor like “drop the needle” can mean start the song sharply. A literal prop needs a reason to exist. |
| A visual device is loved in one passage | Protect that passage. Limit the motif elsewhere, especially if the user names exactly where it belongs. |
| The room or people feel wrong | Try a wider composition, fewer figures, clearer silhouettes and one restrained reaction. Save the reaction until the viewer knows its cause. |
| An impact has no consequence | Put anticipation before contact, make the contact unmistakable, then let one local response cause the next event. Test without shake before adding a brief physical recoil. |
| A small issue can wait until final | Log the named repair and its exact moment. Make only the story-critical correction in the next sketch. Verify the deferred item before delivery. |
| The user asks for more polish | Preserve the accepted medium, composition, timing and story. Improve silhouette, spacing, line quality, movement and sound inside those choices. |
