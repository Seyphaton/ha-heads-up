"""Narration with Kokoro (Apache-2.0). work/voice/bin/python film/narration.py [voice] -> work/voice.wav, work/voice.json

Each line starts after the one before it plus its pause, so the timeline follows the voice.
A name makes the start of a line available to film.js as T.<name>."""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = Path(__file__).parent; WORK = HERE.parent / "work"
LINES = [  # name, pause before, text
    ("i1", 1.0, "Home Assistant knows what happens in your home."),
    ("i2", 0.6, "The garage is open. The washer is done."),
    ("i3", 0.74, "But who hears about it?"),
    ("p1", 1.4, "A standard notification goes to one phone, and that's it."),
    ("p2", 0.74, "You can build the rest with scripts and helpers. But then you maintain it all yourself."),
    ("l1", 1.3, "On its own, it reaches devices, not people."),
    ("l2", 0.67, "It won't remind you, or escalate when nobody reacts."),
    ("l3", 0.67, "It doesn't know who is home."),
    ("l4", 0.67, "Your channels are not in sync."),
    ("l5", 0.67, "And your dashboard shows no banner, and no pop-up."),
    ("h1", 1.6, "This is Heads Up."),
    ("h2", 0.6, "One action sends your message to the channels you pick."),
    ("c1", 0.81, "A banner on your dashboard."),
    ("c2", 0.96, "A pop-up over whatever is open."),
    ("c3", 0.96, "A push to your phone."),
    ("c4", 0.96, "Speech on your speakers."),
    ("c5", 0.96, "Email."),
    ("c6", 1.11, "And a personal inbox."),
    ("a1", 3.2, "You pick people, not phones."),
    ("a2", 0.67, "Or a group that follows presence: whoever is home,"),
    ("a3", 0.59, "whoever is in a zone,"),
    ("a4", 0.67, "or whoever left last."),
    ("o1", 1.33, "Policies decide what happens next."),
    ("o2", 0.67, "Remind, when nobody reacts."),
    ("o3", 0.67, "Escalate to more people."),
    ("o4", 0.67, "Stay quiet at night."),
    ("o5", 0.67, "Or wait until the person is home."),
    ("o6", 0.74, "You set them once, outside your automations."),
    ("e0", 1.33, "Let's see it in action, with the water leak."),
    ("e1", 0.74, "One Heads Up action, for everyone at home."),
    ("e2", 2.0, "Water in the basement."),
    ("e3", 1.18, "Ben is at home, so it pops up on his screen, with a picture from the camera."),
    ("e4", 1.33, "The wall tablet in the kitchen is set to show a banner."),
    ("e5", 1.33, "Nobody reacts. After five minutes, a policy also tells the people who are away."),
    ("e6", 2.9, "So now Mia gets it too."),
    ("e7", 1.33, "And the kitchen speaker says it."),
    ("e8", 1.33, "Then Ben taps Acknowledge."),
    ("e8b", 0.74, "That one tap stops the reminders for everyone."),
    ("e9", 1.33, "The message is tied to the sensor. Once it is dry, the message clears."),
    ("z1", 2.2, "Heads Up is free and open source."),
    ("z2", 0.59, "Install it from the Marketplace, and start with one message."),
]
TAIL = 4.0
voice = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
k = Kokoro(str(WORK / "models/kokoro-v1.0.onnx"), str(WORK / "models/voices-v1.0.bin"))
R = 24000; t = 0.0; info, parts = [], []
for name, gap, s in LINES:
    x, r = k.create(s, voice=voice, speed=1.05, lang="en-gb" if voice[0] == "b" else "en-us"); assert r == R
    on = np.flatnonzero(np.abs(x) > .01); x = x[max(0, on[0] - 480): on[-1] + 2400]
    x = x * (10 ** (-20 / 20) / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)))
    t += gap; info.append({"name": name, "start": round(t, 2), "end": round(t + len(x) / R, 2), "text": s}); parts.append((t, x)); t += len(x) / R
L = np.ceil(t + TAIL); track = np.zeros(int(L * R), np.float32)
for a, x in parts: i = int(a * R); track[i:i + len(x)] += x
tag = sys.argv[2] if len(sys.argv) > 2 else ""
sf.write(WORK / f"voice{tag}.wav", np.clip(track, -1, 1), R); (WORK / f"voice{tag}.json").write_text(json.dumps({"voice": voice, "length": float(L), "lines": info}, indent=1))
print(voice, "length", L)
