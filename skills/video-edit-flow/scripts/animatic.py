#!/usr/bin/env python3
"""Editable flat animatic. Replace the drawings, cue sheet and music for each story."""
import argparse
from functools import lru_cache
import math
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from checks import check_bounds, check_count, check_sync

WIDTH, HEIGHT, FPS, RATE = 960, 540, 24, 48000
INK, PAPER, RED, GREEN = '#17192c', '#fff7e6', '#ff775d', '#72e1bf'
# Seconds in the finished film, including the first attack and the closing hold.
ALERTS = (0, .5, 1)
QUESTION = 1.5
LOOK = 3
MATCHES = (4, 4.375, 4.75)
MERGE, ANSWER, END = 5.5, 6.5, 8.5
CHANNELS = ('Web', 'Mail', 'Mobile')
INCIDENT = '#184'


def ease(t, start, end):
    u = min(1., max(0., (t - start) / (end - start)))
    return u * u * (3 - 2 * u)


def pulse(elapsed):
    """Short, grounded response at contact. Full size on either side."""
    if not 0 <= elapsed < .32:
        return 1.
    return 1 + .14 * math.sin(math.pi * elapsed / .32) * (1 - elapsed / .32)


def bell(pen, x, y, size, angle):
    """All points share the same pivot, including the clapper."""
    def point(dx, dy):
        return (x + size * (dx * math.cos(angle) - dy * math.sin(angle)),
                y + size * (dy * math.cos(angle) + dx * math.sin(angle)))

    points = [point(-.78, .5), point(-.57, .15)]
    for i in range(25):
        a = i * math.pi / 24
        points.append(point(-.56 * math.cos(a), -.18 - .61 * math.sin(a)))
    points.extend([point(.57, .15), point(.78, .5), points[0]])
    pen.line(points, fill=INK, width=max(2, round(size * .095)), joint='curve')
    pen.circle(point(0, .74), radius=size * .115, fill=INK)


def picture(frame, font, observed):
    t = frame / FPS
    image = Image.new('RGB', (WIDTH, HEIGHT), INK)
    pen = ImageDraw.Draw(image)

    def title(copy, y, size, colour=PAPER, x=WIDTH // 2, box=None):
        opts = dict(font=font(size), anchor='mm')
        bounds = pen.textbbox((x, y), copy, **opts)
        check_bounds(frame=frame, label=copy, bounds_px=bounds,
                     safe_rect_px=box or (36, 24, WIDTH-36, HEIGHT-24))
        pen.text((x, y), copy, fill=colour, **opts)

    active = sum(t >= cue for cue in ALERTS)
    if t < QUESTION:
        title(f"{active} alert" + ("." if active == 1 else "s."), 102, 78)
    elif t < LOOK:
        title("3 outages?", 102, round(80 * pulse(t-QUESTION)), RED)
    elif t < ANSWER:
        title("Incident ID", 102, 54)
    else:
        title("1 outage.", 102, 80, GREEN)

    pull = ease(t, MERGE, ANSWER)
    open_card = ease(t, LOOK - .35, LOOK + .38)
    # Reuse the badge boundary as the evidence card and finally a single badge.
    stretch = open_card * (1 - pull)
    half_width = 85 + 42 * stretch
    half_height = 85 + 49 * stretch
    for j, cue in enumerate((ALERTS[1], ALERTS[0], ALERTS[2])):
        if t < cue:
            continue
        x = round(480 + (j - 1) * 292 * (1 - pull))
        age = t - cue
        y = 309
        r = pulse(age) if t < LOOK else 1
        box = (x-half_width*r, y-half_height*r, x+half_width*r, y+half_height*r)
        matched = t >= MATCHES[j]
        pen.rounded_rectangle(box, radius=round(84*r - 58*stretch),
                              fill=GREEN if matched else PAPER)
        if t < LOOK:
            swing = .34 * math.sin(22*age) * math.exp(-6*age)
            bell(pen, x, y, 56*r, swing)
            if age < .32:
                # The two short marks belong only to the bell sounding now.
                for direction in (-1, 1):
                    dx = direction * (64 + 90 * age)
                    pen.line((x+dx, y-74, x+dx*1.22, y-96), fill=RED, width=5)
        elif t < MERGE:
            title(CHANNELS[j], y-54, 29, INK, x, box)
            pen.line((x-86, y-15, x+86, y-15), fill=INK, width=2)
            if matched:
                title(INCIDENT, y+47, round(56*pulse(t-MATCHES[j])), INK, x, box)
                observed.setdefault(CHANNELS[j], t)
            else:
                for offset in (-33, 0, 33):
                    pen.circle((x+offset, y+47), radius=6, fill=INK)
    if t < QUESTION:
        # Count actual paper spans across a clear band below the clappers.
        strip = np.asarray(image.crop((0, 372, WIDTH, 373)))[0, :, 0] > 220
        shown = np.count_nonzero(strip[1:] & ~strip[:-1])
        check_count(frame=frame, label='alerts', displayed_count=active, actual_count=shown)
    if t >= MERGE:
        title(INCIDENT, 309, 45, INK)
    if t >= ANSWER:
        title("Three channels. One incident.", 463, 33)

    return image


def guide(path):
    """Original temporary score. The gap belongs to the question."""
    mix = np.zeros(round(RATE * END))

    def note(at, midi, level, length):
        start = round(at * RATE)
        x = np.arange(round(length * RATE)) / RATE
        phase = math.tau * 440 * 2 ** ((midi-69)/12) * x
        tone = np.sin(phase + .3*np.sin(phase*2)) + .11*np.sin(phase*3)
        env = np.minimum(x/.003, 1) * np.minimum((x[-1]-x)/.05, 1)
        mix[start:start+len(x)] += level * tone * env * np.exp(-3.6*x/length)

    def beat(at, gain):
        x = np.arange(round(.24 * RATE)) / RATE
        phase = math.tau * (56*x + 1.6*(1 - np.exp(-58*x)))
        start = round(at * RATE)
        mix[start:start+len(x)] += gain * np.sin(phase) * np.exp(-24*x)

    for t, pitch in zip(ALERTS, (69, 72, 76), strict=True):
        note(t, pitch, .31, .33)
        note(t, pitch-24, .26, .44)
    note(QUESTION, 70, .31, .88)
    note(QUESTION, 46, .22, .89)
    note(LOOK, 50, .33, .71)
    note(LOOK + .5, 57, .18, .27)
    for t in (LOOK, LOOK + .5, *MATCHES, MERGE, ANSWER):
        beat(t, .35)
    for t, pitch in zip(MATCHES, (69, 72, 76), strict=True):
        note(t, pitch, .31, .33)
        note(t, pitch-24, .29, .46)
    for i, pitch in enumerate((76, 72, 69)):
        note(MERGE + .25*i, pitch, .23, .36)
    for pitch in (38, 57, 65, 72, 76):
        note(ANSWER, pitch, .18, 1.65)
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', ''))
        out.writeframes((np.tanh(mix)*28500).astype('<i2').tobytes())


def render(output, font_path):
    @lru_cache(maxsize=32)
    def font(size):
        return ImageFont.truetype(str(font_path), size)

    observed = {}
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        track = Path(tmp)/'guide.wav'
        movie = Path(tmp)/'sketch.mp4'
        guide(track)
        command = ['ffmpeg', '-v', 'error', '-nostdin', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                   '-s', f'{WIDTH}x{HEIGHT}', '-r', str(FPS), '-i', 'pipe:0', '-i', str(track),
                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p',
                   '-c:a', 'aac', '-movflags', '+faststart', str(movie)]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            for i in range(round(END * FPS)):
                encoder.stdin.write(picture(i, font, observed).tobytes())
        if encoder.returncode:
            raise RuntimeError(f'FFmpeg exited with {encoder.returncode}')
        check_sync(intended_s=dict(zip(CHANNELS, MATCHES, strict=True)),
                   measured_s=observed, tolerance_s=1/FPS)
        output.hardlink_to(movie)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--font', type=Path, required=True)
    args = parser.parse_args()
    try:
        render(args.output, args.font)
    except (OSError, ValueError, RuntimeError, AssertionError) as error:
        parser.exit(1, f'Sketch failed: {error}\n')
