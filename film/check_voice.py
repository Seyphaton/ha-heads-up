import subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=sys.argv[1])
for f in sys.argv[2:]:
    print("==", f)
    for s in m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32), beam_size=5)[0]: print(f"{s.start:6.2f} {s.end:6.2f} {s.text}  [{s.avg_logprob:.2f}]")
