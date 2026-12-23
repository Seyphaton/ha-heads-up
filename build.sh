#!/bin/bash
# Builds everything in out/ from the captures in work/clips:  ./build.sh   (first time: ./setup.sh)
# New captures first: scene/ (camera pictures), demo/intro.mjs, demo/form.mjs, demo/record.mjs leak (needs the demo home, demo/compose.yml).
# The length and every cut follow the narration (film/narration.py).
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p out work/seg
VOICE=am_michael; NAME=${NAME:-heads-up}; N=6; export PRESENCE=${PRESENCE:-map} # map or people
# Without the voice model (./setup.sh voice) the narration in work/voice.wav stays as it is.
if [ -f work/models/kokoro-v1.0.onnx ]; then work/voice/bin/python film/narration.py $VOICE; else echo "No voice model: using the narration in work/voice.wav"; fi
L=$(python3 -c "import json;print(int(json.load(open('work/voice.json'))['length']))")
python3 film/sound.py work/sound.wav &
: > work/seg/list.txt
for i in $(seq 0 $((N-1))); do echo "file '$i.mp4'" >> work/seg/list.txt; node film/render.mjs video $((i*L/N)) $(((i+1)*L/N)) work/seg/$i.mp4 & done
wait
# The bed goes down while the narrator speaks; one fixed gain at the end, so nothing pumps.
MIX="[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,asplit[v][k];[1:a]volume=2.2[b];[b][k]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=500[d];[v][d]amix=inputs=2:normalize=0"
ffmpeg -loglevel error -y -i work/voice.wav -i work/sound.wav -filter_complex "$MIX" -c:a pcm_f32le work/mix.wav
I=$(ffmpeg -hide_banner -i work/mix.wav -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}')
G=$(python3 -c "print(-16-($I))")
M=out/$NAME.mp4
ffmpeg -loglevel error -y -f concat -i work/seg/list.txt -i work/mix.wav -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,alimiter=limit=0.8:level=false" -ar 48000 -c:a aac -b:a 192k -t $L -movflags +faststart -map_metadata -1 $M
python3 film/subtitles.py work/voice.json out/$NAME.en.srt
# Loop: the message arrives, five minutes, one tap, the sensor is dry.
CUT=$(python3 - <<'P'
import json
V={l["name"]:l for l in json.load(open("work/voice.json"))["lines"]}; T=lambda n:V[n]["start"]
c=[(T("e2")-.3,T("e2")+4.2),(V["e5"]["end"]+1.0,T("e6")-.55),(T("e8")-.1,T("e8")+3.4),(T("e9")+1.4,T("e9")+4.0)]
print(";".join(f"[0:v]trim={a:.2f}:{b:.2f},setpts=PTS-STARTPTS[v{i}]" for i,(a,b) in enumerate(c))+";"+"".join(f"[v{i}]" for i in range(len(c)))+f"concat=n={len(c)}:v=1,fps=12,scale=960:-1:flags=lanczos")
P
)
ffmpeg -loglevel error -y -i $M -filter_complex "$CUT" -an -c:v libx264 -crf 12 work/loop.mp4
ffmpeg -loglevel error -y -i work/loop.mp4 -filter_complex "scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 out/heads-up-loop.gif &
(node film/render.mjs frames -1 && ffmpeg -loglevel error -y -i work/frames/thumb.png -vf scale=1280:720:flags=lanczos -q:v 2 out/thumbnail.jpg) &
wait
ls -l out
