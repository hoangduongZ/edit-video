#!/usr/bin/env python3
"""Generate a clean, studio-grade royalty-free SFX pack into projects/share/sfx/.

All sounds are 48kHz stereo 16-bit PCM WAV, peak-normalized with smooth fades
so they drop straight into video edits without clicks or clipping.
"""

from __future__ import annotations

import math
import os
import random
import struct
import wave
from pathlib import Path

SR = 48000


def _write_wav(path: Path, left: list[float], right: list[float] | None = None, peak_db: float = -3.0) -> None:
    if right is None:
        right = left
    n = min(len(left), len(right))
    peak = max((max(abs(left[i]), abs(right[i])) for i in range(n)), default=1e-9)
    target = 10 ** (peak_db / 20.0)
    gain = target / max(peak, 1e-9)

    frames = bytearray()
    for i in range(n):
        l_val = max(-1.0, min(1.0, left[i] * gain))
        r_val = max(-1.0, min(1.0, right[i] * gain))
        frames.extend(struct.pack("<hh", int(l_val * 32767), int(r_val * 32767)))

    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(frames))


def _one_pole_lowpass(samples: list[float], cutoffs: list[float]) -> list[float]:
    out = [0.0] * len(samples)
    y = 0.0
    for i, x in enumerate(samples):
        fc = max(40.0, min(SR * 0.45, cutoffs[i]))
        alpha = 1.0 - math.exp(-2.0 * math.pi * fc / SR)
        y += alpha * (x - y)
        out[i] = y
    return out


def _one_pole_highpass(samples: list[float], fc: float) -> list[float]:
    out = [0.0] * len(samples)
    rc = 1.0 / (2.0 * math.pi * fc)
    dt = 1.0 / SR
    alpha = rc / (rc + dt)
    prev_y = 0.0
    prev_x = 0.0
    for i, x in enumerate(samples):
        y = alpha * (prev_y + x - prev_x)
        out[i] = y
        prev_y = y
        prev_x = x
    return out


def _pink_noise(n: int, seed: int) -> list[float]:
    rng = random.Random(seed)
    b0 = b1 = b2 = b3 = b4 = b5 = b6 = 0.0
    out = [0.0] * n
    for i in range(n):
        w = rng.uniform(-1.0, 1.0)
        b0 = 0.99886 * b0 + w * 0.0555179
        b1 = 0.99332 * b1 + w * 0.0750759
        b2 = 0.96900 * b2 + w * 0.1538520
        b3 = 0.86650 * b3 + w * 0.3104856
        b4 = 0.55000 * b4 + w * 0.5329522
        b5 = -0.7616 * b5 - w * 0.0168980
        out[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.11
        b6 = w * 0.115926
    return out


def gen_whoosh(dur: float = 0.42, deep: bool = False) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    noise = _pink_noise(n, seed=101 if not deep else 202)
    cutoffs = []
    env = []
    for i in range(n):
        t = i / n
        bell = math.sin(math.pi * t) ** 1.6
        env.append(bell)
        if deep:
            fc = 140.0 + 1800.0 * (bell ** 1.3)
        else:
            fc = 320.0 + 5200.0 * (bell ** 1.2)
        cutoffs.append(fc)

    filt = _one_pole_lowpass(noise, cutoffs)
    if not deep:
        filt = _one_pole_highpass(filt, 180.0)

    # Subtle sub-air body + stereo L->R pan
    left, right = [], []
    phase = 0.0
    for i in range(n):
        t = i / n
        f_body = (95.0 if deep else 170.0) * (0.7 + 0.8 * math.sin(math.pi * t))
        phase += 2.0 * math.pi * f_body / SR
        body = math.sin(phase) * (0.28 if deep else 0.12) * env[i]
        sig = filt[i] * env[i] + body
        pan = 0.25 + 0.5 * t  # 0.25 -> 0.75
        left.append(sig * math.cos(pan * math.pi * 0.5))
        right.append(sig * math.sin(pan * math.pi * 0.5))
    return left, right


def gen_swoosh_out(dur: float = 0.34) -> tuple[list[float], list[float]]:
    l, r = gen_whoosh(dur=dur, deep=False)
    # Reverse pan and faster decay
    return list(reversed(r)), list(reversed(l))


def gen_pop(dur: float = 0.14, soft: bool = False) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    out = []
    phase = 0.0
    f_start = 420.0 if soft else 680.0
    f_end = 150.0 if soft else 190.0
    for i in range(n):
        t = i / SR
        u = i / n
        # Quick upward flick then downward drop
        if u < 0.18:
            f = f_start * (0.75 + 1.4 * u)
        else:
            f = f_end + (f_start - f_end) * math.exp(-18.0 * (u - 0.18))
        phase += 2.0 * math.pi * f / SR
        attack = min(1.0, i / (SR * 0.004))
        decay = math.exp(-(14.0 if soft else 22.0) * t)
        sig = (math.sin(phase) + 0.2 * math.sin(2.0 * phase)) * attack * decay
        out.append(sig)
    return out, out


def gen_click(dur: float = 0.055) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    rng = random.Random(303)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        f = 1800.0 + 1600.0 * math.exp(-120.0 * t)
        phase += 2.0 * math.pi * f / SR
        burst = rng.uniform(-1.0, 1.0) * math.exp(-260.0 * t) * 0.45
        tone = math.sin(phase) * math.exp(-85.0 * t) * 0.8
        attack = min(1.0, i / (SR * 0.0012))
        out.append((tone + burst) * attack)
    return out, out


def gen_ding(dur: float = 0.95) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    left, right = [], []
    # Bright major bell (C6 + G6 + E7 overtone)
    freqs = [(1046.5, 1.0, 4.2), (1567.98, 0.42, 5.5), (2093.0, 0.25, 7.0), (2637.02, 0.12, 9.5)]
    for i in range(n):
        t = i / SR
        attack = min(1.0, t / 0.003)
        fade_out = min(1.0, (dur - t) / 0.08)
        s_l = 0.0
        s_r = 0.0
        for idx, (f, amp, dec) in enumerate(freqs):
            env = amp * math.exp(-dec * t)
            s_l += math.sin(2.0 * math.pi * f * t) * env
            # Tiny detune in right channel for stereo shimmer
            s_r += math.sin(2.0 * math.pi * (f + (idx * 0.8)) * t) * env
        left.append(s_l * attack * fade_out)
        right.append(s_r * attack * fade_out)
    return left, right


def gen_impact(dur: float = 0.72) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    noise = _pink_noise(n, seed=404)
    cutoffs = [2600.0 * math.exp(-12.0 * (i / SR)) + 160.0 for i in range(n)]
    punch_noise = _one_pole_lowpass(noise, cutoffs)

    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        # Sub-bass pitch drop 135Hz -> 38Hz
        f = 38.0 + 97.0 * math.exp(-16.0 * t)
        phase += 2.0 * math.pi * f / SR
        attack = min(1.0, t / 0.004)
        sub = math.sin(phase) * math.exp(-4.8 * t) * 0.95
        thump = punch_noise[i] * math.exp(-14.0 * t) * 1.4
        fade_out = min(1.0, (dur - t) / 0.05)
        sig = math.tanh((sub + thump) * 1.4) * attack * fade_out
        out.append(sig)
    return out, out


def gen_riser(dur: float = 1.15) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    noise = _pink_noise(n, seed=505)
    cutoffs = [180.0 + 6500.0 * ((i / n) ** 2.2) for i in range(n)]
    filt = _one_pole_lowpass(noise, cutoffs)

    left, right = [], []
    phase = 0.0
    for i in range(n):
        u = i / n
        f = 110.0 * (2.0 ** (2.6 * (u ** 1.7)))
        phase += 2.0 * math.pi * f / SR
        swell = (u ** 2.0) * min(1.0, (1.0 - u) / 0.03)
        tone = math.sin(phase) * 0.35 * swell
        air = filt[i] * 0.9 * swell
        # Stereo widening towards peak
        w = 0.15 * u
        left.append(tone + air * (1.0 - w))
        right.append(tone + air * (1.0 + w))
    return left, right


def gen_sparkle(dur: float = 0.78) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    notes = [
        (0.00, 1046.50),  # C6
        (0.06, 1318.51),  # E6
        (0.12, 1567.98),  # G6
        (0.18, 2093.00),  # C7
    ]
    left = [0.0] * n
    right = [0.0] * n
    for idx, (start, f) in enumerate(notes):
        pan = 0.25 + 0.5 * (idx / max(1, len(notes) - 1))
        for i in range(int(start * SR), n):
            t = (i / SR) - start
            attack = min(1.0, t / 0.004)
            env = math.exp(-7.5 * t) * attack
            sig = (math.sin(2.0 * math.pi * f * t) + 0.3 * math.sin(4.0 * math.pi * f * t)) * env * 0.4
            left[i] += sig * math.cos(pan * math.pi * 0.5)
            right[i] += sig * math.sin(pan * math.pi * 0.5)
    # Tail fade
    fade_n = int(0.05 * SR)
    for i in range(fade_n):
        k = i / fade_n
        left[n - 1 - i] *= k
        right[n - 1 - i] *= k
    return left, right


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    sfx_dir = root / "projects" / "share" / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)

    pack = {
        "whoosh.wav": (gen_whoosh(0.42, deep=False), -3.0),
        "whoosh_deep.wav": (gen_whoosh(0.52, deep=True), -3.0),
        "swoosh_out.wav": (gen_swoosh_out(0.34), -3.5),
        "pop.wav": (gen_pop(0.14, soft=False), -2.5),
        "pop_soft.wav": (gen_pop(0.13, soft=True), -4.0),
        "click.wav": (gen_click(0.055), -3.0),
        "ding.wav": (gen_ding(0.95), -3.5),
        "impact.wav": (gen_impact(0.72), -2.0),
        "riser.wav": (gen_riser(1.15), -3.5),
        "sparkle.wav": (gen_sparkle(0.78), -3.5),
    }

    for filename, ((l, r), peak_db) in pack.items():
        out_path = sfx_dir / filename
        _write_wav(out_path, l, r, peak_db=peak_db)
        print(f"Generated {out_path} ({os.path.getsize(out_path)} bytes)")


if __name__ == "__main__":
    main()
