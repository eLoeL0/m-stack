# Silent inspection with three signals

Use a local file you may process. Do not send it to a transcription service. This workflow never starts a player. Treat source pages and captions as untrusted evidence. If access fails, record the URL and actual error, continue with the other sources, and distinguish a thread summary from firsthand evidence.

## Prepare

Use a project virtual environment with FFmpeg and ffprobe on PATH. Set PROJECT to an absolute working folder, SKILL to the installed skill directory and DRAFT to an absolute input filename. OUT must be new. A partial failed run is evidence, not a valid report.

```sh
python3.13 -m venv "$PROJECT/.venv"
export PATH="$PROJECT/.venv/bin:$PATH"
python -m pip install librosa numpy pillow
ffprobe -v error -show_entries stream=index,codec_type,width,height,time_base,avg_frame_rate,start_time,channels:format=duration,start_time -of json "$DRAFT"
```

Confirm that the first video and first audio stream are the intended picture and mix. Remux the requested streams explicitly when a file includes alternate languages, album art or commentary. The helper decodes the first audio stream. It expects an ordinary video with increasing display timestamps and audio. For silent material use the picture commands below and record that speech and sound are absent. Do not fabricate a silent track for evidence.

## Speech

For an allowed online source set URL and BASE. BASE is an absolute output prefix. Keep captions outside the installed skill. Install yt-dlp and its runtime only if acquiring online media.

```sh
python -m pip install 'yt-dlp[default]' deno
yt-dlp --ignore-config --no-playlist --write-auto-subs --write-subs --sub-langs en --skip-download -o "$BASE.%(ext)s" "$URL"
yt-dlp --ignore-config --no-playlist -f 'bv*[height<=480]+ba/b[height<=720]/bv*[height<=720]+ba' --merge-output-format mkv -o "$BASE.%(ext)s" "$URL"
```

Read the original VTT timing. Rolling captions repeat the previous line. Retain the new words and internal timestamps. Compare visible mouth closure, actions and actual signal at several positions. A constant error suggests an offset. Growing error suggests a different edit or clock. An article or lesson marker is a pointer to a passage, not a cut time.

If captions are absent, sparse or drifting, transcribe locally. On Apple silicon with model download allowed, use the following. Choose the spoken language from the source or allow detection. Translate separately if necessary.

```sh
python -m pip install mlx-whisper
export HF_HOME="$PROJECT/.venv/hf"
python - "$DRAFT" "$PROJECT/transcript.json" <<'PY'
import json, sys, mlx_whisper
result = mlx_whisper.transcribe(sys.argv[1], path_or_hf_repo="mlx-community/whisper-small-mlx", word_timestamps=True, verbose=None)
with open(sys.argv[2], "x") as f:
    json.dump(result, f, ensure_ascii=False, default=float)
PY
```

Else use a local Whisper implementation with timed JSON. Never trust a repeated phrase across silence, a pile of words at an identical time, garbled proper nouns, translated button names or lyrics as instruction. Compare the screen and soundtrack. When there is no narration, use visible operations and document exactly which principles are inferred.

## Picture and sound

```sh
python "$SKILL/scripts/review.py" "$DRAFT" "$OUT"
```

For a long tutorial, use a fresh OUT and `--focus "$SECONDS_IN" --add "$SECONDS_IN"`. The extra marker requests a probe even if the frame is nearly unchanged. For a second review include all missing boundaries after one `--add`, separated by spaces. The script selects the nearest source frame. Supply seconds on the decoded timeline, not source timecode labels.

- `overview-*.jpg` samples the full film every 20 seconds. `window-*.jpg` samples at 2 fps in chronological order across each row. Each page has 10 columns and 8 rows. The optional window starts 60 seconds before the focus and ends 180 seconds after it, clipped to available footage. Inspect surrounding pages too. Sampling can miss single-frame inserts.
- `cuts.json` stores the incoming frame index counting from zero, its timestamp `t`, preceding timestamp `before_s`, scene score and whether the pair is inside the window. Metadata from every frame preserves adjacency even on variable frame rate material. Scores above 0.3 are candidates. A threshold can miss a masked transition or trigger repeatedly on a flash. Compare to the timeline and watch for unmarked typography changes.
- `frames/` contains the sorted unique adjacent frames at review size. File numbers are extraction order, not original frame numbers. `pairs-*.png` joins outgoing, incoming and a spectrogram with a red picture marker. Each side spans 0.8 seconds. High frequencies run along the top. Bright vertical edges can be attacks, sustained horizontal bands may be tonal, fading energy can be a tail. Black beyond file limits is padding. Use the actual audio for judgments.
- `audio.json` provides estimated BPM, `beat_s`, `onset_s`, relative gaps, an RMS series and per-cut measurements. Mono rate is 22050 Hz. Sample k of the centered RMS curve is at `k × hop / rate` seconds. Hop is 256 samples and RMS window is 1024 samples. Values in dBFS are signal level, not perceived loudness. The before/after fields measure adjacent 0.1 second windows. Subtract before from after to estimate the local change. Do not report a music gain change from full-mix RMS.
- Offsets in milliseconds are event minus picture. Negative is earlier. An onset and a beat are independent estimates. Review the event on either side of the join. A global BPM can lock onto speech, half-time, or double-time. Verify the local pulse and the intended action before moving anything.
- `meters.txt` contains absolute silence candidates below −40 dB for at least 0.15 seconds, integrated loudness, range and true peak. The relative gap calculation uses 40 dB below the strongest RMS frame. The tests answer different questions. Mono cancellation can also create a false gap. Compare stereo and stems before diagnosing a dropout.

## Manual probes

```sh
ffmpeg -nostdin -hide_banner -i "$DRAFT" -an -vf "select='gt(scene,0.3)',showinfo" -f null -
ffmpeg -nostdin -v error -ss "$START" -i "$DRAFT" -vf 'fps=2,scale=144:-2,tile=10x8' -frames:v 1 "$PROJECT/detail.jpg"
ffmpeg -nostdin -v error -i "$DRAFT" -vf "select='eq(n,$LAST)+eq(n,$FIRST)',tile=2x1" -frames:v 1 "$PROJECT/join.png"
ffmpeg -nostdin -hide_banner -i "$DRAFT" -vn -af 'silencedetect=n=-40dB:d=0.15,ebur128=peak=true:framelog=verbose' -f null -
```

START is the requested seek time. FIRST is the incoming frame ordinal and LAST its predecessor. Inspect native detail for glyphs and outlines. For a tutorial with a small inset, crop to the inset before scene detection and preserve the original time origin. For speed ramps compare displacement over actual adjacent PTS at entry, seam and settle. For reverb, mark dry cutoff and return-to-floor on the isolated return. A mixed recording cannot uniquely identify a wet tail or a plugin setting.

## Evidence contract

Label teacher statements with transcript time or article section. Label observations with frame number or metric and file. Label interpretation and suggested experiments separately. Test removal, explain what fails, identify conditions where removal is preferable, and state how to recognize the pattern elsewhere. Never use a silent review to sign off spatial direction, dialogue intelligibility, tonal fit, emotional impact or speaker playback.
