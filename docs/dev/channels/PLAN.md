# Custom channels: build plan (Phase 24, D-301, D-302)

Branch `feature/custom-channels`, from `main` at `a5cbcce`. Step one: a fixed destination per channel. Step two: a destination per person. Both built.

## Stored (subentry type `channel`, title = name)
| Key | Value |
|---|---|
| `channel_id` | `custom_[a-z0-9_]{1,40}`, set at creation, unique, never changes |
| `target_mode` | `fixed` (the only value in step one; chosen at creation) |
| `target_kind` | `entity` (`notify.send_message`) or `service` (`notify.<name>`) |
| `entity_id` | with `entity` |
| `service`, `service_target`, `service_data` | with `service`; the last two optional (list of text, mapping), sent as `target` and `data` |
| `title`, `message` | templates with `{severity}`, `{title}`, `{message}`, `{id}`, `{tag}`; empty: the message's own title and text |
| `quiet` | `send` (default) or `skip`: what a Quiet hours "send quietly" does |
| `per_minute` | 1 to 600, default 10; critical is counted, never held back |

## Behaviour (fixed destination)
- No recipients: ledger recipient `""`, like Persistent Notification. `to.custom_*` is refused; a call's `audience` and `recipients` do not reach it.
- `entity`: fails with `target_missing` or `target_unavailable` before the call (HA raises no error, N-127). A title the entity cannot take (no `TITLE` feature) goes in front of the text.
- No buttons, no clear. An update does not send again (`already_sent`), and keeps the `sent` row.
- An unknown or deleted channel resolves to `UnavailableChannel` (`channel_unavailable`); a policy naming one still delivers its other channels and is listed as `channel_missing`.
- Policies: Escalation, Reminder, Deliver, Fallback and Quiet hours accept custom channels. Presence holds a channel with one destination for the household only when it is selected (D-319; first built without it). Summarize holds them like any channel.
- Watch rules reach them through policies, like every hub channel (parity, D-100).
- Inbox "All notifications": no copy.
- Action form: the channel lists of `notify` and `clear_notifications` get the custom channels at runtime (`async_set_service_schema`).

## Step two (D-304, D-305)
| `target_mode` | Channel holds | Profile holds in `custom_targets[channel_id]` |
|---|---|---|
| `fixed` | the destination | nothing |
| `person_target` | optional `service_data` | `{entity_id}` or `{service}` |
| `person_value` | `service`, optional `service_data` | `{values: [..]}` |

- Accepted channels of a profile may name custom channels; none by default. Additive: no migration beyond D-302, no changed calls.
- Resolution as popup: persons from `recipients` or `audience`; skips `recipient_disabled`, `channel_not_accepted`, `no_destination`.
- Ledger recipient and `person`: the person.
- Presence: covered when a policy names no channel. Messages between people: offered. Inbox copies: yes.
- Templates add `{person}`, `{person_id}`.

## Order of work
1. Model, channel, registry, engine, setup.
2. Store versions 3 (D-302).
3. Actions and action form.
4. Subentry flow, policies, rename and attention.
5. Reach table, diagnostics, test command.
6. Panel.
7. Docs, records, `make check`, `make hassfest`, `make dev-smoke`.
