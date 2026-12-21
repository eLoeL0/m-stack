#!/usr/bin/env python3
"""Read a local draft silently. Report candidate edits and mix evidence, never taste."""
import argparse
from bisect import bisect_left
import json
from pathlib import Path
import re
import os
import subprocess as sp
import sys

os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')

import librosa as lr
import numpy as np
from PIL import Image, ImageDraw, ImageOps

RATE = 22050
HOP = 256
SIZE = 1024
SIDE = 0.8


def ff(file, *args, log='error'):
    cmd = ['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-loglevel', log,
           '-threads', '3', '-filter_threads', '2', '-i', str(file), *map(str, args)]
    r = sp.run(cmd, capture_output=True)
    if r.returncode:
        message = r.stderr.decode(errors='replace')
        raise ValueError(message if len(message) < 2800 else message[:1200] + '…' + message[-1600:])
    return r


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False) + '\n')


def picture(file, out, focus, manual):
    # Score all frames, retaining the original ordinal even for variable-rate media.
    vf = ("select='gte(scene,0)',metadata=mode=print:key=lavfi.scene_score:file=-,"
          "split[all][hits];[hits]metadata=mode=select:key=lavfi.scene_score:value=0.3:function=greater,showinfo,nullsink;"
          "[all]fps=1/20:round=up,scale=128:-2,tile=10x8")
    res = ff(file, '-an', '-vf', vf, '-fps_mode', 'passthrough', '-q:v', '3', out/'overview-%03d.jpg', log='info')
    lines = re.findall(rb'frame:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:(\S+)\s+lavfi.scene_score=(\S+)', res.stdout)
    tb = re.search(rb'config in time_base:\s*(\d+)/(\d+)', res.stderr)
    if not lines or not tb:
        raise ValueError('Missing picture PTS or scene metadata')
    times = [int(p) * int(tb[1]) / int(tb[2]) for _, p, _, _ in lines]
    if any(int(row[0]) != i for i, row in enumerate(lines)) or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError('Discontinuous index or non-increasing video PTS. Inspect timestamps first.')
    scores = [float(row[3]) for row in lines]
    hits = {i for i, score in enumerate(scores) if i and score > 0.3}
    for t in manual:
        if not times[0] < t <= times[-1]:
            raise ValueError(f'Additional boundary {t} outside video')
        hits.add(max(1, min(range(len(times)), key=lambda i: abs(times[i] - t))))
    if focus is not None and not 0 <= focus <= times[-1]:
        raise ValueError('Focus outside video')
    start, end = (0, times[-1]) if focus is None else (max(0, focus-60), min(times[-1], focus+180))
    cuts = [dict(frame=i, before_s=round(times[i-1], 6), t=round(times[i], 6),
                 score=scores[i], paired=start <= times[i] <= end) for i in sorted(hits)]
    write(out/'cuts.json', cuts)
    idx = sorted({i for c in cuts if c['paired'] for i in [c['frame']-1, c['frame']]})
    frames = out/'frames'
    frames.mkdir()
    if idx:
        # A flat sum hits FFmpeg's expression-depth limit on dense edits.
        def select(indices):
            if len(indices) == 1:
                return f'eq(n,{indices[0]})'
            m = len(indices)//2
            return f'if(lt(n,{indices[m]}),{select(indices[:m])},{select(indices[m:])})'

        expr = select(idx)
    window = f'trim=start={start}:end={end+0.001},setpts=PTS-STARTPTS,fps=2:round=up,scale=144:-2,tile=10x8'
    args = ['-an', '-vf', window, '-fps_mode', 'passthrough', '-q:v', '3', out/'window-%03d.jpg']
    if idx:
        args += ['-an', '-vf', f"trim=end_frame={idx[-1]+1},select='{expr}',scale=320:-2",
                 '-fps_mode', 'passthrough', '-q:v', '2', frames/'%06d.jpg']
    ff(file, *args)
    if len(list(frames.glob('*.jpg'))) != len(idx):
        raise ValueError('Frame extraction count mismatch')
    print(f'{len(times)} frames | {len(cuts)} boundaries | {len(idx)} adjacent frames | window {start:.3f}–{end:.3f} s', flush=True)
    return cuts, {i: frames/f'{k:06}.jpg' for k, i in enumerate(idx, 1)}


def nearest(events, t):
    k = bisect_left(events, t)
    near = events[max(k-1, 0):k+1]
    return round((min(near, key=lambda x: abs(x-t))-t)*1000) if near else None


def level(y):
    return round(float(20*np.log10(max(1e-6, np.sqrt(np.mean(y*y))))), 2) if len(y) else None


def sound(file, out, cuts):
    raw = ff(file, '-vn', '-map', '0:a:0', '-af', f'aresample={RATE}:first_pts=0',
             '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-').stdout
    y = np.frombuffer(raw, dtype='<f4')
    if not y.size:
        raise ValueError('No decodable audio samples')
    scan = ff(file, '-vn', '-map', '0:a:0', '-af',
              'silencedetect=n=-40dB:d=0.15,ebur128=peak=true:framelog=verbose',
              '-f', 'null', '-', log='info').stderr.decode(errors='replace')
    (out/'meters.txt').write_text(scan)
    rms = lr.feature.rms(y=y, frame_length=SIZE, hop_length=HOP)[0]
    # Bound spectrogram memory. Keep context across blocks and discard overlap.
    block, pad = HOP*4096, HOP*16
    parts = []
    for pos in range(0, len(y), block):
        left = max(0, pos-pad)
        chunk = y[left:pos+block+pad]
        strength = lr.onset.onset_strength(y=chunk, sr=RATE, hop_length=HOP)
        offset = (pos-left)//HOP
        parts.append(strength[offset:offset+block//HOP])
    env = np.concatenate(parts)
    onsets = lr.onset.onset_detect(onset_envelope=env, sr=RATE, hop_length=HOP, units='time')
    bpm, beats = lr.beat.beat_track(onset_envelope=env, sr=RATE, hop_length=HOP, units='time')
    onsets, beats = [np.round(v, 6).tolist() for v in (onsets, beats)]
    gaps = []
    pos = 0
    intervals = lr.effects.split(y, top_db=40, frame_length=SIZE, hop_length=HOP) if y.any() else []
    for a, b in intervals:
        if a-pos >= RATE*0.15:
            gaps.append([pos/RATE, int(a)/RATE])
        pos = int(b)
    if len(y)-pos >= RATE*0.15:
        gaps.append([pos/RATE, len(y)/RATE])
    events = []
    for c in cuts:
        t = c['t']
        i = round(t*RATE)
        span = round(0.1*RATE)
        events.append(dict(t=t, onset_ms=nearest(onsets, t), beat_ms=nearest(beats, t),
                           before_dbfs=level(y[max(0, i-span):i]), after_dbfs=level(y[i:i+span])))
    data = dict(rate=RATE, hop=HOP, rms_window=SIZE, bpm=float(np.ravel(bpm)[0]),
                beat_s=beats, onset_s=onsets, gaps_relative_s=gaps,
                rms_dbfs=np.round(20*np.log10(np.maximum(1e-6, rms.astype(float))), 2).tolist(),
                cuts=events)
    write(out/'audio.json', data)
    print(f"{len(onsets)} onsets | {len(beats)} beats | {data['bpm']:.2f} estimated BPM | {len(gaps)} relative gaps", flush=True)
    return y, events


def sheets(out, cuts, paths, y, events):
    chosen = [(c,e) for c,e in zip(cuts,events) if c['paired']]
    for first in range(0, len(chosen), 10):
        group = chosen[first:first+10]
        page = Image.new('RGB', (960, len(group)*158))
        draw = ImageDraw.Draw(page)
        for row, (c,e) in enumerate(group):
            top = row*158
            draw.text((4,top), f"f{c['frame']}   {c['before_s']} > {c['t']} s     onset {e['onset_ms']} ms     beat {e['beat_ms']} ms     RMS {e['before_dbfs']} / {e['after_dbfs']} dBFS", fill='white')
            for col, n in enumerate((c['frame']-1, c['frame'])):
                with Image.open(paths[n]) as im:
                    page.paste(ImageOps.pad(im, (248,140)), (col*250,top+16))
            mid, half = round(c['t']*RATE), round(SIDE*RATE)
            buf = np.zeros(2*half, dtype=np.float32)
            lo, hi = max(0,mid-half), min(len(y),mid+half)
            if hi > lo:
                buf[lo-mid+half:hi-mid+half] = y[lo:hi]
            mag = np.abs(lr.stft(buf, n_fft=SIZE, hop_length=HOP)) / (SIZE/4)
            db = 20*np.log10(np.maximum(mag, 1e-5))
            im = Image.fromarray(np.uint8(np.clip((db[::-1]+90)*255/90,0,255))).resize((456,140))
            page.paste(ImageOps.colorize(im, '#080d26', '#fff0aa'), (502,top+16))
            draw.line((730,top+16,730,top+155), fill='red')
        page.save(out/f'pairs-{first//10+1:03}.png')
    print(f'{(len(chosen)+9)//10} paired spectrum sheets | {out}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path, help='fresh output directory')
    parser.add_argument('--focus', type=float, help='restrict sheets to a teaching window in seconds')
    parser.add_argument('--add', type=float, nargs='+', default=[], help='additional visual boundaries in seconds')
    a = parser.parse_args()
    if not a.input.is_file():
        parser.error('Input must be an existing file')
    a.output.mkdir(parents=True, exist_ok=False)
    cuts, paths = picture(a.input.resolve(), a.output, a.focus, a.add)
    y, events = sound(a.input.resolve(), a.output, cuts)
    sheets(a.output, cuts, paths, y, events)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, sp.SubprocessError) as exc:
        sys.exit(f'Review failed: {exc}')
