"""Synthesizes the sound track (own work, no samples). python sound.py out.wav"""
import array, json, math, sys, wave
from pathlib import Path
V = json.loads((Path(__file__).parent.parent / "work/voice.json").read_text())
T = {l["name"]: l["start"] for l in V["lines"]}
R, L = 48000, V["length"]
N = int(R * L)
buf = [0.0] * N
def add(t, dur, f):
    a = int(t * R)
    for i in range(int(dur * R)):
        if 0 <= a + i < N: buf[a + i] += f(i / R)
def pad(t):  # two low fifths that move slowly, fades in 1.5 s and out in the last 3 s
    e = min(1, t / 1.5) * min(1, (L - t) / 3)
    chords = [(110, 164.81, 220), (98, 146.83, 220), (87.31, 130.81, 220), (98, 146.83, 196)]
    s = 0.0
    k = t / 7.5; i = int(k); x = min(1, (k - i) * 7.5 / 1.5)
    for c, w in ((chords[i % 4], x), (chords[(i - 1) % 4], 1 - x)):
        if w > 0: s += w * sum(math.sin(2 * math.pi * f * t + j) * g for j, (f, g) in enumerate(zip(c, (.5, .3, .16))))
    return .085 * e * s * (1 + .12 * math.sin(2 * math.pi * .13 * t))
add(0, L, pad)
tick = lambda t: .10 * math.exp(-t * 60) * math.sin(2 * math.pi * 1250 * t) * min(1, t * 2000)
def chime(t):
    s = 0
    for f, d in ((659.25, 0), (880, .13)):
        if t > d: u = t - d; s += math.exp(-u * 5) * min(1, u * 300) * (math.sin(2 * math.pi * f * u) + .25 * math.sin(4 * math.pi * f * u))
    return .15 * s
for n in ("c1", "c2", "c3", "c4", "c5", "c6", "o2", "o3", "o4", "o5", "e4", "e7", "l1", "l2", "l3", "l4", "l5"): add(T[n] - .1, .2, tick)
for t in (T["i2"], T["i2"] + 1.5): add(t, .2, tick)
add(T["e8"] + 1.15, .2, tick)
for t in (T["h1"] - .4, T["e2"] + .5, T["e6"] - .1): add(t, 1.4, chime)
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R)
out = array.array("h")
for s in buf: v = int(max(-1, min(1, s)) * 32767); out.append(v); out.append(v)
w.writeframes(out.tobytes()); w.close()
print("peak", 20 * math.log10(max(map(abs, buf))))
