#!/usr/bin/env python3
"""Write short PCM WAV cues used by the game."""

import math
import struct
import wave
from pathlib import Path

OUT = Path("/agent/app/src/main/res/raw")
RATE = 22050


def write_wav(path: Path, samples: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        frames = b"".join(
            struct.pack("<h", max(-32767, min(32767, int(sample * 32767))))
            for sample in samples
        )
        wav.writeframes(frames)


def tone(freq: float, duration: float, volume: float = 0.45, fade: float = 0.02) -> list[float]:
    n = int(RATE * duration)
    fade_n = max(1, int(RATE * fade))
    out = []
    for i in range(n):
        env = 1.0
        if i < fade_n:
            env = i / fade_n
        elif i > n - fade_n:
            env = max(0.0, (n - i) / fade_n)
        out.append(volume * env * math.sin(2 * math.pi * freq * i / RATE))
    return out


def silence(duration: float) -> list[float]:
    return [0.0] * int(RATE * duration)


def main() -> None:
    write_wav(OUT / "countdown.wav", tone(880, 0.12, 0.4))
    write_wav(OUT / "countdown_go.wav", tone(1174, 0.22, 0.5))
    success = tone(523, 0.09) + tone(659, 0.09) + tone(784, 0.16, 0.5)
    write_wav(OUT / "success.wav", success)
    skip = tone(420, 0.08, 0.4) + silence(0.03) + tone(280, 0.14, 0.35)
    write_wav(OUT / "skip.wav", skip)
    print("wrote sounds", list(OUT.glob("*.wav")))


if __name__ == "__main__":
    main()
