# Heads Up: the video

The film about [Heads Up](https://github.com/Seyphaton/ha-heads-up) and everything needed to change it. This branch has its own history and is never merged into `main`.

The finished files are in `out/`: the film (1920x1080, 2:24), English subtitles, the thumbnail and a short loop.

## Build

Needs ffmpeg, Node 22 and Python 3. Written and tested on macOS.

```bash
./setup.sh
```

```bash
./build.sh
```

`build.sh` writes everything in `out/` again, in about a minute.

## Change something

| Change | Where | Then |
|---|---|---|
| Spoken text, pauses | `LINES` in `film/narration.py` | `./setup.sh voice` once, then `./build.sh`. Every cut follows the narration |
| Pictures, captions, order | `film/film.js`; drawing helpers in `film/engine.js`, crops in `film/crops.js` | `./build.sh` |
| Look at single frames first | `node film/render.mjs frames 12.5 40` | Pictures are in `work/frames/` |
| Presence scene | `film/presence_map.js` (in the film), `film/presence_people.js` (alternative without a map) | `PRESENCE=people ./build.sh` builds the alternative |
| Background sound | `film/sound.py` | `./build.sh` |
| Narrator | `VOICE` in `build.sh` | `./build.sh` |
| 3D scenes: the opening and the six channels | `scene/devices.py`, screens in `scene/screens.mjs` | `python3 scene/seq.py`, then `scene/render_devices.sh` (Blender, about 25 minutes; `scene/render_devices.sh intro` renders one, set up for a Mac with Metal) |
| Camera pictures | `scene/basement.py`, `scene/garage.py`, then `node scene/grade.mjs` | Render the scenes that show them again |
| Screen recordings | The demo home, below | `./build.sh` |

## Record the screens again

The recordings in `work/clips/` come from a demo Home Assistant with invented people, in its own container and port. It needs Docker and uv.

```bash
demo/start.sh
```

Then, one after another, because they use the same home: `node demo/intro.mjs`, `node demo/form.mjs`, `node demo/inbox.mjs` and `node demo/record.mjs leak` (about 7 minutes, five of them are a real wait). They write over the files in `work/clips/`.

`HEADS_UP=<commit>` before `demo/start.sh` films another version of the integration. Delete `demo/integration/` first if it exists. Logins for the demo home are created on your machine and are not committed.

## Sources and licences

| Part | Source | Licence |
|---|---|---|
| Screens, 3D scenes, camera pictures, sound | Made for this film | As this repository |
| Narrator | [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), voice `am_michael`, run with kokoro-onnx (MIT) | Apache-2.0 |
| Inter, JetBrains Mono | [rsms/inter](https://github.com/rsms/inter), [JetBrains/JetBrainsMono](https://github.com/JetBrains/JetBrainsMono), downloaded by `setup.sh` | SIL OFL 1.1 |
| Icons and Roboto inside the screens | Home Assistant's interface | Apache-2.0 |
| Icons in the opening, `film/icons.js` | [Material Design Icons](https://github.com/Templarian/MaterialDesign-JS) | Apache-2.0 |
| iPhone push, logo | Heads Up repository | As this repository |

The phone in the opening, the push on the lock screen and the mail in the channel overview are illustrations. The people and the home are invented.
