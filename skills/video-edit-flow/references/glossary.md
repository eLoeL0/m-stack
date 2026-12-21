# Editing vocabulary

## Time and story

- **Beat** can mean a musical pulse or a meaningful story change. A successful command can be a story beat inside one continuous shot.
- **Accent** is a stressed sound, word, pose or impact. It can fall between regular pulses.
- **Assembly** is the complete story in rough order before local finishing. **Picture lock** is the agreed point beyond which picture timing changes require downstream rechecks.
- **Coverage** is the available set of views of the action. **Handles** are unused source frames or samples before and after a selected excerpt.
- **In and out** delimit used material. Specify whether the out is exclusive. Never count the outgoing frame again in the incoming clip.
- **Slip** changes which source frames occupy an unchanged timeline interval. **Roll** moves a shared edit point while keeping the surrounding total duration. **Ripple** shifts later events when a duration changes.
- **Ellipsis** omits implied time or repeated steps. **Jump cut** makes a discontinuity visible between related views. A jump cut may be intentional.
- **Reaction** shows the consequence on a person. A **button** is the final gesture, sound or line that completes a beat. A **callback** gives an earlier cue new relevance.
- **Hold** is protected time for reading or feeling. It can include subtle live motion. A **freeze** repeats a specific frame.
- **PTS** is the presentation timestamp of a decoded frame or audio packet. Use its time base. **VFR** means variable frame duration, so dividing frame index by average rate can misplace an edit.

## Picture

- **Eye trace** is the viewer's attention path across and between frames. A **focal anchor** is the recognizable detail that lets the viewer follow it.
- **Match cut** links shots by a corresponding shape, action, sound or idea. A **graphic match** aligns geometry. A **match on action** continues movement through a change in view.
- **Screen direction** is apparent travel within the image. **Eyeline** is where the person seems to look. **Axis** is the spatial reference whose crossing can reverse apparent travel.
- **Blocking** is the placement and travel of actors or objects. **Parallax** is relative movement at different depths.
- **Pan** rotates the view sideways. A **whip pan** uses rapid travel and blur. A **push-in** moves toward the subject. A crop can imitate magnification but cannot create missing depth.
- **Speed ramp** varies source playback speed over time. **Easing** changes how a property accelerates or decelerates. In a source-time graph, slope represents playback speed.
- **Plate** is the underlying image. **Matte** controls where a layer appears. **Occlusion** means a nearer element hides a farther one. **Registration** aligns corresponding features.
- **Difference blend** makes equal pixels dark, exposing discrepancies. **Halftone** builds tone from a printed dot pattern. **Grain** is fine irregular texture. **Posterizing time** reduces the rate of unique pictures.
- **Luminance** relates to brightness. **Hue** identifies the color family. **Saturation** describes color intensity. A hue-versus-saturation curve selectively changes intensity by hue.

## Sound

- **J-cut** starts incoming sound over outgoing picture. **L-cut** lets outgoing sound survive into incoming picture. Both are split edits.
- **Sound bridge** connects views with continuing audio. A sustained shared event can bridge many angles without a fresh onset.
- **Onset** is the detected start of a change in energy or spectrum. **Transient** is a short attack. **Crest** is the local peak. **Tail** is what remains after the direct event.
- **Room tone** is the local background without the featured action. **Ambience** describes the broader environment. **Foley** recreates physical detail such as cloth, steps or handling.
- **Whoosh** suggests movement. **Riser** builds expectation. **Impact** punctuates arrival. **Click** articulates a small action. A sound can serve more than one role.
- **Stem** is an isolated group of rendered tracks. A **bus** routes and processes a group. A **send** feeds a separate effect path and the **return** brings its result back.
- **Dry** is the direct signal. **Wet** is the effected signal. **Impulse response** describes a system's response to a short excitation. Convolution applies that response to another signal.
- **Ducking** lowers a competing source during a priority event. **Masking** occurs when one sound makes another difficult to perceive.
- **RMS** estimates signal energy over a window. **dBFS** measures level relative to digital full scale. **LUFS** describes loudness with weighting and integration. **True peak** estimates peaks between sample instants. These measures are not interchangeable.
- **Spectrogram** displays frequency against time with intensity representing energy. A continuous band can suggest a bridge, but it does not identify a source.
- **VO** means voice-over. **CTA** is the action the viewer should take. **EDL** is the list of edits mapping source material to the output timeline.
