#!/usr/bin/env python3
"""Generate subtle UI sound effects (tick.wav, chime.wav) for code explainer videos."""

import math
import os
import struct
import sys
import wave

SAMPLE_RATE = 48000


def write_wav(path: str, samples: list[float]) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s))
            iv = int(v * 32767)
            frames.extend(struct.pack("<hh", iv, iv))
        wf.writeframes(bytes(frames))


def make_tick(duration: float = 0.055) -> list[float]:
    n = int(SAMPLE_RATE * duration)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 65.0)
        sig = (
            0.55 * math.sin(2.0 * math.pi * 880.0 * t)
            + 0.25 * math.sin(2.0 * math.pi * 1760.0 * t)
        )
        out.append(0.35 * env * sig)
    return out


def make_chime(duration: float = 0.26) -> list[float]:
    n = int(SAMPLE_RATE * duration)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        attack = min(1.0, t / 0.012)
        decay = math.exp(-t * 11.0)
        env = attack * decay
        sig = (
            0.50 * math.sin(2.0 * math.pi * 587.33 * t)   # D5
            + 0.35 * math.sin(2.0 * math.pi * 880.00 * t) # A5
            + 0.20 * math.sin(2.0 * math.pi * 1174.66 * t) # D6
        )
        out.append(0.32 * env * sig)
    return out


def main() -> int:
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    tick_path = os.path.join(out_dir, "tick.wav")
    chime_path = os.path.join(out_dir, "chime.wav")
    write_wav(tick_path, make_tick())
    write_wav(chime_path, make_chime())
    print(f"Generated: {tick_path}")
    print(f"Generated: {chime_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
