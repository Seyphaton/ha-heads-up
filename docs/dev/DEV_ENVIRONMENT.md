# Dev environment

## Python (tests, lint)
- Python 3.14 via `uv` (HA 2026.9.4 and 2026.10.4 require `>=3.14.2`, N-23).
- `make setup` creates `.venv/` from `pyproject.toml` + `uv.lock`.
- `home-assistant-frontend==20260826.7` is a dev dependency because the manifest depends on `frontend`; without it the `frontend` component fails to set up in tests (`No module named 'hass_frontend'`, N-26).

## Card tests (Node)
- Node 22 and npm. `package.json` holds only the dev dependency vitest 3.2.4; the card has no runtime npm dependencies (D-021). `node_modules/` is gitignored.
- `make test-card` runs `npm install` and `npx vitest run`.

## Local Home Assistant (Docker)
- Requires Docker (verified with Docker Desktop 29.9.2 on macOS arm64, 2026-10-25). The Docker Desktop CLI lives in `~/.docker/bin`; add it to `PATH` if `docker` is not found.
- `make dev-up` starts `homeassistant/home-assistant:2026.11.2` (the latest stable release, D-237) as container `heads-up-dev`. `HU_DEV_CONFIG=<folder>` runs it on another config folder than `dev/ha-config`, for example the folder of another checkout of this repository.
- URL: http://127.0.0.1:8124 (loopback only).
- Config: `dev/ha-config/configuration.yaml` (committed). Runtime state (`.storage`, DB, logs) is gitignored.
- The integration is mounted read-only from `custom_components/heads_up`. After a Python change: `docker restart heads-up-dev`. The card file is read from disk on each request; reload the dashboard after editing `heads-up-card.js`.
- To try the card by hand, create a dashboard with `type: custom:heads-up-card` (admin WebSocket `lovelace/dashboards/create`, then `lovelace/config/save`) and create banners with `heads_up.create_banner`. For the browser pane, log in as a dev user and set `hassTokens` in localStorage instead of typing the password.
- `automation:` and `script:` load `dev/ha-config/automations.yaml` and `scripts.yaml` (gitignored; `make dev-up` creates them empty). Use them to run the examples from `docs/examples.md`.
- Test entities: `input_boolean.test_window`, `input_boolean.test_leak`, `input_select.test_mode`.
- First start: `make dev-onboard` runs onboarding via the HA API, creates `dev-admin` (admin) and `dev-user` (non-admin), links a person to each, and adds the Heads Up entry through its config flow. Generated passwords go to `dev/dev-credentials.env` (gitignored).
- `make dev-reset` deletes runtime state; run `make dev-onboard` again after the next start.
- Only `dev/ha-config/configuration.yaml` is tracked; everything else in `dev/ha-config/` is gitignored.
- `make dev-logs` follows the container log.

## Hub stubs (dev only)
- The dev instance has no real devices and no notify platforms. For the hub end-to-end checks it loads a tiny dev-only component, `dev/stub_components/hub_stub`, mounted read-only into the container by `dev/docker-compose.yml` and enabled by the line `hub_stub:` in `dev/ha-config/configuration.yaml`. It is never part of the integration and never shipped.
- It registers the recording notify services `notify.mobile_app_stub_phone` and `notify.mobile_app_stub_tablet`, two fake media players (`media_player.hub_stub_kitchen` with the announce feature, `media_player.hub_stub_office` without), the notify entity `notify.hub_stub_screen` (custom channels, D-301), and the service `hub_stub.reset`.
- Every call is recorded with its data in `sensor.hub_stub_calls` (state: number of calls, attribute `calls`: the last 50, each with `domain`, `service`, `data`, `time`), so `dev/smoke.py` can check tags, buttons and text that the hub sent. `uv run python dev/smoke.py stub` (part of `make dev-smoke`) proves the stub records.
- Not stubbed: `tts.speak` and Assist satellites (they need entity platforms that are larger than a stub); the unit tests cover them with the fakes of `tests/hub/helpers.py`. After a change under `dev/stub_components/`, restart the container.


## hassfest
- `make hassfest` runs `ghcr.io/home-assistant/hassfest` with `--platform linux/amd64`; the image has no arm64 variant (N-30).
- `make dev-smoke` includes `channels_person`, `channels` and `channels_verify`.
- The branch with custom channels raises the store versions (D-302): an instance that ran it does not load on an older branch. Either `make dev-reset`, or run the branch on a copy: copy `dev/ha-config` elsewhere and set `HU_DEV_CONFIG=<copy>` for every compose and make call.
