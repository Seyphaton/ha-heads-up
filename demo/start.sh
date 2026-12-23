#!/bin/bash
# Creates the demo home (first time) and starts it at http://127.0.0.1:8125. Needs Docker, uv and ./setup.sh.
# HEADS_UP=<commit> picks the version of the integration; the film shows 34bdf5b.
set -euo pipefail
cd "$(dirname "$0")"; C=${HEADS_UP:-34bdf5b645a6741b2e2ae0a8183a6869a15f58e3}
if [ ! -d integration ]; then
  git cat-file -e "$C^{commit}" 2>/dev/null || git fetch -q origin main
  mkdir integration; git -C "$(git rev-parse --show-toplevel)" archive "$C" custom_components/heads_up | tar -x -C integration
fi
mkdir -p ha-config/www; cp ../work/basement_{dry,wet}.jpg ha-config/www/; cp ../work/basement_garage.jpg ha-config/www/garage.jpg
[ -f ha-config/automations.yaml ] || echo '[]' > ha-config/automations.yaml
[ -f ha-config/scripts.yaml ] || echo '{}' > ha-config/scripts.yaml
docker compose up -d
until curl -sf -o /dev/null http://127.0.0.1:8125/manifest.json; do sleep 1; done; sleep 5
if [ ! -f credentials.json ]; then for s in setup_home add_admin dashboard after; do uv run -q --no-project --python 3.12 --with aiohttp python $s.py; done; fi
echo "Ready. Stop it with: docker compose -f demo/compose.yml down"
