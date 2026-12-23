import json, sys
f = lambda t: f"{int(t//3600):02}:{int(t//60%60):02}:{int(t%60):02},{int(round(t%1*1000)):03}"
with open(sys.argv[2], "w") as o:
    for i, l in enumerate(json.load(open(sys.argv[1]))['lines'], 1): o.write(f"{i}\n{f(l['start'])} --> {f(l['end'])}\n{l['text']}\n\n")
