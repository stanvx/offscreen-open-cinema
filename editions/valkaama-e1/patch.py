"""patch.py film.f32 avi.f32: fill the film's one silent hole, in place, from the maker's AVI."""

import sys

import numpy as np

RATE = 48_000
AVI_STARTS = 2230 * RATE  # build.sh cuts the AVI here
FADE = 480  # 10 ms at each end

film = np.memmap(sys.argv[1], np.float32, "r+").reshape(-1, 2)
avi = np.fromfile(sys.argv[2], np.float32).reshape(-1, 2)

# The hole: the longest run of exact zeros in the four seconds around it.
start = 2253 * RATE
zero = np.flatnonzero(np.diff(np.r_[0, np.all(film[start : start + 5 * RATE] == 0, 1), 0]))
begin, end = max(zip(zero[::2], zero[1::2]), key=lambda run: run[1] - run[0])
begin, end = start + begin, start + end
assert 1.2 < (end - begin) / RATE < 1.3, (begin, end)


def offset(at):
    """Samples from a film position to the same sound in the AVI cut, by cross-correlation."""
    want = film[at : at + 2 * RATE].mean(1)
    size = len(want) + len(avi)
    match = np.fft.irfft(np.fft.rfft(avi.mean(1), size) * np.conj(np.fft.rfft(want, size)), size)
    found = int(match[: len(avi) - len(want)].argmax())
    likeness = np.corrcoef(want, avi[found : found + len(want)].mean(1))[0, 1]
    assert likeness > 0.95, likeness
    return found - at


before, after = offset(begin - 3 * RATE), offset(end + RATE)
assert abs(before - after) <= 48, (before, after)
a, b = begin - FADE, end + FADE
patch = avi[a + before : b + before]
ramp = np.linspace(0, 1, FADE, dtype=np.float32)[:, None]
gain = np.ones((b - a, 1), np.float32)
gain[:FADE], gain[-FADE:] = ramp, ramp[::-1]
film[a:b] = film[a:b] * (1 - gain) + patch * gain
film.flush()
print(f"filled {a / RATE:.3f} s to {b / RATE:.3f} s, AVI offset {(before + AVI_STARTS) / RATE * 1000:.1f} ms")
