# Speech: design proposal

Status: proposal, 2026-12-27. Step A approved and built 2026-12-28 (D-333). Steps B and C are not approved.

## 1. Weak points

1.1 and 1.2 are fixed by step A. 1.1 also applied to Assist satellites, whose announce call returns only after playback.

Found by reading the code and the player integrations of HA 2026.10. None was reproduced on a device.

### 1.1 Speakers start one after another

`HubEngine._send` awaits each delivery in turn. `SpeakChannel.deliver` returns only after the service call and, for a player without announce that reports `playing`, after playback ends (up to 30 s). A message to three such speakers can be heard room by room. The later deliveries of other channels of the same message wait too.

### 1.2 Alexa Devices media players

The speaker list offers every `media_player`. The media player of the `alexa_devices` integration has no `MEDIA_ANNOUNCE`, so Heads Up calls `play_media` with a `media-source://tts/...` ID. That integration passes the ID to Alexa as a music search phrase (`async_play_media` calls `async_call_alexa_music`). Nothing is said, and the delivery can still be recorded as sent. The same integration has `notify` entities `speak` and `announce` per device.

### 1.3 Volume on Music Assistant

The Music Assistant player announces with its own volume setting and reads `extra.announce_volume`. Heads Up sets the main volume first and puts it back after an estimate. Inference, not tested: the requested volume may not apply to the announcement, and the music volume jumps meanwhile.

### 1.4 Music on players without announce

`play_media` replaces what is playing and nothing resumes it.

## 2. Proposal

### A. Delivery fixes

A1. Parallel speech. The policy chain stays sequential and synchronous. The speak calls of one send step are collected and run with `asyncio.gather`, then recorded in the planned order. The wait for the end of playback moves into a background task that keeps the speaker's lock, so no caller waits for it. The task is cancelled on unload.

A2. Alexa Devices. For a player of platform `alexa_devices`, speak through the `notify` entity of the same device: `announce`, else `speak`, with `notify.send_message`. Volume works as today through `volume_set`; the restore uses the text estimate. No usable notify entity: the delivery fails with a reason. Open: which of the two entities (announce plays a tone first), and the longest text Alexa takes.

### B. Sound quality

B1. Clip volume for more platforms. `CLIP_VOLUME_PLATFORMS` becomes a table of platform, `extra` key and scale: `sonos` `volume` 0 to 1, `music_assistant` `announce_volume` (integer, scale 0 to 100 to be verified), `squeezebox` `announce_volume` 0 to 1.

B2. Attention tone. Setting "Tone before speech" (on or off, per severity) and a call field `chime`. Satellites: `preannounce`, and `preannounce_media_id` for an own sound. Music Assistant: `use_pre_announce`, `pre_announce_url`. Other players: no tone, because two plays in a row cut each other off. Today satellites always play their default tone.

B3. Do not interrupt music. Option for players without announce: skip speech below critical while the player is `playing`, with the reason `speaker_busy`. A Fallback policy can then use another channel. Snapshot and restore of playback is not proposed: it differs per platform and fails in ways a user cannot see.

### C. New abilities

C1. Play a sound or file instead of text: a call field `speak_media` (a media-source ID or URL). This also plays stored recordings.

C2. `voice` and `language` per call.

### Not proposed

- Recording with the microphone. It needs an upload endpoint, audio storage, transcoding, retention rules and HTTPS. That is an intercom, not a notification.
- A dashboard card to send speech. An automation or script button does it today.
- Playback activity entities per speaker.

## 3. Effects

| Step | Restart | Notification path | Dashboards | Storage |
| --- | --- | --- | --- | --- |
| A | yes | touched: order and timing of speech, new calls to `notify` | no change | none |
| B | yes | touched: player calls | no change | new options |
| C | yes | touched | no change | new message fields |

Parity (rule 9): speech exists only for actions and policies (D-206), so B and C add no watch rule fields.

## 4. Order and tests

A first, since it repairs what exists. Then B, then C. Each step is one approval.

Tests use stub players with and without `MEDIA_ANNOUNCE`, stub `notify` entities and a slow `play_media`. Real speakers (Sonos, Music Assistant, Alexa, Cast) stay unverified until someone tries them; a beta release is the place for that.

Before building, verify in `HA_API_NOTES.md` at the tested versions 2026.9.4 and 2026.10.4: the `alexa_devices` entities, the `extra` keys and scales, and the satellite tone fields.
