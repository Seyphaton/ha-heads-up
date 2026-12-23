#!/bin/bash
# ./setup.sh         what build.sh needs: fonts and the browser that draws the frames
# ./setup.sh voice   also the narrator, needed only to change the spoken text (about 340 MB)
set -euo pipefail
cd "$(dirname "$0")"
for t in ffmpeg node python3; do command -v $t >/dev/null || { echo "Install $t first"; exit 1; }; done
(cd work && npm ci --no-audit --no-fund && npx playwright install chromium)
[ "${1:-}" = voice ] || exit 0
command -v uv >/dev/null || { echo "Install uv first"; exit 1; }
[ -d work/voice ] || uv venv -q --python 3.12 work/voice
uv pip install -q --python work/voice/bin/python kokoro-onnx==0.6.1 soundfile==0.14.0 numpy==2.5.5 onnxruntime==1.32.0
mkdir -p work/models; cd work/models
get() { [ -f "$1" ] || curl -fL --retry 3 -o "$1" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$1"; echo "$2  $1" | shasum -a 256 -c -; }
get kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
get voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
