import json, os, sys
from pathlib import Path
W = Path(__file__).parent.parent / "work"
for clip, lead in (("in_banner", 1.0), ("in_popup", 1.0)):
    c = json.loads((W / f"clips/{clip}/clip.json").read_text()); d = W / f"seq/{clip}"; d.mkdir(parents=True, exist_ok=True); F = c["frames"]
    for i in range(130):
        at = c["marks"]["show"] - lead + i / 30; f = [x for x in F if x["t"] <= at] or F[:1]; o = d / f"{i+1:04d}.jpg"
        if o.is_symlink() or o.exists(): o.unlink()
        os.symlink(W / f"clips/{clip}/{f[-1]['file']}", o)
