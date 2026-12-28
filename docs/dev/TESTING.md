# Testing

| What | How | Command |
|---|---|---|
| Integration logic | pytest + `pytest-homeassistant-custom-component` 0.13.375 (HA 2026.10.4) | `make test` |
| One test | | `make test ARGS="tests/test_config_flow.py::test_second_entry_aborts"` |
| Restart safety | unload + reload entry from persisted store; `freezer` moves time past `expires_at` | `tests/test_restart.py` |
| Real instance | `dev/smoke.py`: REST actions with response, sensor, per-user dismiss over WebSocket as `dev-admin`/`dev-user`, admin-only clear, container restart, persistence; condition on `input_boolean.test_window` + `people: [person.dev_user]`; watch rule added through the REST subentry flow, seen by both users, `not_dismissible` / `rule_banner`, container restart, rule deleted over WebSocket | `make dev-smoke` (calls `clear_all`, so it removes every banner on the dev instance; it deletes only the rule named "Smoke window") |
| Lint / types | ruff, mypy strict on `custom_components/heads_up` | `make lint`, `make typecheck` |
| Manifest / translations | hassfest Docker image | `make hassfest` (needs Docker) |
| Docs | banned words, placeholders; YAML examples in user docs validated against action schemas; fields: schema == services.yaml == docs/actions.md; card options: `CONFIG_KEYS` == `docs/card.md` table, card examples use only those | `make docs-check` |
| Card logic | vitest 3.2.4 on the card module's exported pure functions (65 tests; needs Node 22, `npm install` runs inside the target) | `make test-card` |
| Documented examples | the YAML of `docs/examples.md` is installed on the dev HA through the config API (entity IDs swapped for `input_boolean.test_window`, `person.dev_user`), run, and the banners checked per user; REST and WebSocket calls with a dev token. Not scripted in the repo | manual, see N-43, N-44 |
| Card in browser | manual matrix against dev HA (sections/masonry/panel, light/dark, 768×1024 and 1280×800, admin and `dev-user`, dismiss, tap with confirmation, restart, empty card); results in DESIGN §11; a six-card dashboard view on the dev HA covers the Phase 7 options | manual |

## Test files

| File | Covers |
|---|---|
| `tests/conftest.py` | `entry` (loaded entry, `options` fixture overridable per module), `create` (calls `create_banner` with response), `banners(entry)` |
| `tests/test_config_flow.py` | single entry, setup/unload |
| `tests/test_create.py` | defaults, all fields, timeout forms, validation, upsert, created event, `not_loaded` |
| `tests/test_clear.py` | `clear_banner` by id/tag/both, `clear_all`, cleared events |
| `tests/test_limits.py` | eviction order, critical never evicted, `too_many_banners` |
| `tests/test_restart.py` | timeout expiry, persistence across reload, expiry while down, storage removal |
| `tests/test_websocket.py` | subscribe/updates, per-user and global dismiss, errors, admin clear, `show_all`, subscription cleanup |
| `tests/test_sensor_options.py` | count sensor, options flow, cleared default timeout |
| `tests/test_conditions.py` | once/recurring, recurring needs a condition, unavailable, removed entity, state list/attribute, restart re-evaluation, tracker release |
| `tests/test_people.py` | targeting per user, users without person, person created later, payload privacy |
| `tests/test_rules.py` | watch rules: visibility, state list/attribute, unavailable/removed, disabled, edit/delete, `{name}`, people, reload without store writes, limits and sensor, clear actions, dismissal rules, `rule_banner`, events, no events at setup, WebSocket |
| `tests/test_empty_operators.py` | `empty` and `not_empty`: matcher, schema, banners and rules (attribute, unavailable, `for`), rule form without a prefilled State |
| `tests/test_for_template.py` | condition `for` (schema, wait, reset, reload, replace, clear, operators) and template conditions (show/hide, recurring, errors, `now()`, reload, tracking), rules with `for`, rule flow `for` |
| `tests/hub/test_history_store.py` | message history store: recent messages and log across a restart, ended while stopped, age limit, clear, damaged store, diagnostics (D-324) |
| `tests/card/messages-filter.test.js` | Message Log filters |
| `tests/test_older_than.py` | the `older_than` operator: schema, timer, restart, watch rule (D-326) |
| `tests/test_multi_rules.py` | one rule for several entities: filters, banners, dismissals, the limit of 50 (D-326) |
| `tests/test_multi_summary.py` | the summary banner: counting, new and leaving entities, dismiss, snooze, acknowledge, restart, switching Show (D-329) |
| `tests/test_multi_rules_ui.py` | the rule flow, history key, live count and Needs attention for such rules (D-326) |
| `tests/test_for_restart.py` | `for` waits over a restart, the 7 day limit, watch rules on unavailable entities (D-323) |
| `tests/test_operators.py` | condition operators: matcher per operator and boundary, `check_state` codes, action schema (defaults, rejections), stored banners and rules with `not_equals`, numeric on attribute, unavailable, old rule without `operator`, rule flow with operator and error codes |
| `tests/test_rules_flow.py` | rule subentry flow: defaults, all fields, `entity_not_found`, blank message, empty state list, same entity twice, reconfigure |
| `tests/test_dismiss_many.py` | `heads_up/dismiss_many`: per-user dismissal in one update, global scope removal, skipped IDs, empty list, `not_loaded` |
| `tests/test_storage_corruption.py` | a damaged banner entry in readable storage is skipped and logged; the others load (undecodable files: N-45, checked on the dev HA) |
| `tests/hub/helpers.py`, `tests/hub/conftest.py` | hub fakes (H0a): `mobile_app_device` (a Companion registration: `mobile_app` config entry with `device_name`, `device_id`, `user_id`; device with identifier `(mobile_app, device_id)`; `device_tracker` entity with `unique_id` = `device_id`; the person's `device_trackers`; the recording notify service `notify.mobile_app_<slug>`, N-70, N-71), `fake_notify` (a recording `notify` service), `fake_speakers` (players with and without the announce feature, an Assist satellite, tts; recorded `play_media`, `tts.speak`, `announce`, `volume_set`, N-65, N-66), `persistent_capture` (N-67); helpers `set_person` (`home`, `not_home`, a zone, `unavailable`, `None` stored as `unknown`, N-63), `fire_app_action` (`mobile_app_notification_action` with `context.user_id`, N-72), `tick` (freezer plus timers) |
| `tests/hub/test_scaffolding.py` | the fakes behave like the Home Assistant facts they stand for |
| `tests/hub/test_core_transitions.py` | every manager mutation path emits its typed transition (create, update, severity, each removal reason, user and global dismissal, snooze, elapsed snooze, condition flips, rules incl. delete); bus event payloads unchanged |
| `tests/hub/test_core_notify.py` | `notify` and the shortcuts: banner-only like `create_banner`, response counts, channel and target shapes, unknown names, `clear` versus `clear_banner`, banner recipients, hub off |
| `tests/hub/test_core_engine.py` | ledger and trace bookkeeping, dry-run `plan`, per-message ordering, a failing channel, cancellation on unload, restart without re-sending, vanished messages, hub switched on and off at runtime. `settle()` in `helpers.py` waits for the background deliveries, which `async_block_till_done` does not |
| `tests/hub/test_core_ledger.py` | deliveries store: key and versions, migration hook, damaged rows, removal with the entry |
| `tests/hub/test_core_options.py` | the hub is always on, install token, limit and history defaults, options flow keeps the token |
| `tests/hub/test_audiences_resolution.py` | built-in and custom audiences (every kind), admins, zones, unknown presence per severity |
| `tests/hub/test_audiences_presence.py` | Last to leave and First home sequences, debounce with the time freezer, unknown states, new entity at startup, deleted person, restart |
| `tests/hub/test_recipients_profiles.py` | profile detection with the fake registration (other-integration tracker, missing service, manual add and remove, missing device, rename, channels), push expansion |
| `tests/hub/test_recipients_groups.py` | groups, area expansion, deduplication, empty group and unknown names |
| `tests/hub/test_audiences_flows.py` | the three subentry flows: add, reconfigure, errors, duplicates |
| `tests/hub/test_audiences_notify.py` | `notify` with real audiences, groups and profiles; restart; hub off |
| `tests/hub/test_audiences_ws.py` | `heads_up/hub_preview_audience`: members, skipped, not found, admin only |
| `tests/hub/test_push_payload.py` | push payload: tag and group, level and importance per severity, iOS critical opt-in, lock-screen modes, language, sticky, click action, button order and ids, platform button limits |
| `tests/hub/test_push_lifecycle.py` | replace by tag, all devices of a person, clear on every end, per-user dismissal, snooze and remind, waiting message, ledger tag and person, missing and failing services, no device, restart, startup clear, hub off |
| `tests/hub/test_push_actions.py` | press round trip: dismiss, snooze, own button, user from the person or the event, mismatch, stale, wrong recipient, foreign actions, untrusted tag, listener removed on unload |
| `tests/hub/test_policy_matching.py` | severity and tag matching, empty lists, `policy` field (name, none, disabled), duplicates |
| `tests/hub/test_earlier_delivery.py` | a held, skipped or failed update keeps the earlier delivery for a clear, a dismissal, a snooze and push buttons (D-313) |
| `tests/hub/test_update_not_repeated.py` | mail, speech and a custom channel are not repeated by updates, also around quiet hours, reminders, a clear and a watch rule (D-166, D-310) |
| `tests/hub/test_custom_channels.py` | custom channels (D-301): form, both destinations, templates, failures, no repeat on update, cap, unknown ID, action forms, policies and a watch rule, quiet setting, summary, deleted channel, restart, WebSocket commands, diagnostics |
| `tests/hub/test_custom_channels_person.py` | channels per person (D-304): forms, both modes, skips, call targets, updates and snooze, inbox copy, policies and a watch rule, Presence, messages between people, panel commands, diagnostics |
| `tests/card/custom-channels-person.test.js` | the per-person parts of the panel pages and the inbox card (pure functions) |
| `tests/card/custom-channels.test.js` | the channel form of the panel (pure functions), channel names, Message Log and Test send with a custom channel |
| `tests/hub/test_policy_chain.py` | stage order, skip stops the chain, stubs pass, unknown stage |
| `tests/hub/test_policy_flow.py` | policy form: both types, targets per channel, unknown names, duplicates, reserved name, reconfigure |
| `tests/hub/test_policy_escalation.py` | timing with the freezer, ledger timer row, acknowledge, dismiss counts or not, chain of two, severity change, clear and condition end, overdue step after a restart (once), pending step after a restart, deleted audience reported, disabled, `policy` field, tags |
| `tests/hub/test_policy_reminder.py` | repeat and maximum, acknowledge, snooze pause and resume, everyone dismissed, channel limit, severity filter |
| `tests/hub/test_policy_quiet.py` | window boundaries, midnight, days, clock-change days (Europe/Berlin), quiet marker in the push, Get through and Holds these anyway, wait and release once, restart while held, cleared meanwhile, drop with trace, banner unaffected, reminder skipped, escalation of a rule message |
| `tests/hub/test_policy_away.py` | held for a person away and sent on arrival once, recipients and unknown presence not held, cleared, acknowledged and dismissed meanwhile, maximum wait, restart while held |
| `tests/hub/test_policy_fallback.py` | no_audience, failed, both, not when someone was notified, once per message, no loop, deleted audience reported, waiting message, `policy: none` |
| `tests/hub/test_welcome.py` | admin only, shown until seen, the four items and their policies as decided (Night quiet, Evening summary, Critical delivery, reminder and escalation, Warning reminders), the iOS critical push level, default audience Admins, no speech escalation without speakers, nothing switched off is created, existing policies never changed, idempotent, duplicates skipped, refusals, all policies valid for the form, the four defaults together for a critical message (push at once with Acknowledge, again and speech at 10 minutes, stops on acknowledge) |
| `tests/hub/test_policy_deliver.py` | Deliver: banner and rule messages reach phones at once, again on a new occurrence, other severities left alone, once per message and replaced on update, no second notification on a channel the call already used, quiet hours, held messages, deleted audience, push taken back at the end, restart, `policy: none` |
| `tests/card/welcome.test.js` | the welcome's payload (only switched-on items, audience and speakers only with Critical), result wording, texts per language |
| `tests/hub/test_panel_test_send.py` | admin only, the dry run stores and records nothing, preview equals the ledger of a real delivery (plain, person without device, quiet hours quiet, wait and drop, held by wait, away, summarize), `policy: none`, fallback rows, later steps, refusals like `notify`, hub off, Send test sends exactly one message with the marker (title, tag, id, 10 minutes, policies apply), without title, clear, invalid sends nothing |
| `tests/card/test-send.test.js` | the call from the form values, validation, YAML, result summary, later-step wording, texts and placeholders in every language |
| `tests/hub/test_panel_editors.py` | `panel_config` and `channels_set` admin only, audiences with members and users, groups with speakers and call name, profiles with badges and primary, policies with stored data, choices, entry id and channel settings, hub off, channel settings written and used, invalid settings refused |
| `tests/card/editors.test.js` | YAML of stored data, tags, flow errors (keys, languages, coverage of every flow error), audience, recipient, policy and channel editor logic (validation, flow data, round trip, sentences), texts and placeholders in every language |
| `dev/smoke.py editors` | on the dev instance: create, duplicate refusal, reconfigure through `subentry_id`, admin only, delete |
| `tests/hub/test_panel_attention.py` | each needs-attention check as a pure function: rule entity, device service, person without device, empty group, invalid policy and deleted target, no critical escalation, hub off |
| `tests/hub/test_panel_overview.py` | admin only, active tile counts and states (escalating pending and sent, reminding, snoozed, held, acknowledged), rules tile, rule messages, needs attention end to end, healthy setup, hub off, log kinds and order, names, bounds, recent messages (order, bound, ended, results, restart), trace, first-run hint |
| `tests/hub/test_panel_reach.py` | the reach table: admin only, shape, push level sound, quiet hours quiet, wait and drop, a band entry covering some people, popup off, no user, no device, disabled person, mail without service, speech without speaker or engine, summary and away context |
| `tests/hub/test_panel_audiences.py` | the six audiences with members and times, switched-off audience, admin only |
| `tests/hub/test_stats_store.py` | the history store: records, local day, clock change, 24 months, restart, damaged files, a fault, clear, size of 730 busy days |
| `tests/hub/test_inbox_store.py` | the inbox store (Phase 22): items and read state, reminders and escalations, acknowledge, dismiss, end, counts, retention, the cap of 2000 per person, damaged rows, delayed write, a removed person, restart |
| `tests/card/inbox-card.test.js` | the inbox card's pure functions (config, state wording, ring and mosaic, filter, day groups, paging, timeline, languages, registration wait); the element itself was checked in the browser pane |
| `tests/hub/test_inbox_all.py` | All notifications: which channels leave a copy, speech by presence, copies are read and never counted, a banner for named people and for everyone, promotion by the inbox channel, update, end, reminders, escalation, a held push, profiles that switched the inbox off, a rule message, the cap, the views of the list command, the setting |
| `tests/hub/test_inbox_settings.py` | the inbox settings on the Channels page: defaults, not on the Settings page, the retention range and its immediate effect, the reminder switch, the All notifications switch, Clear inbox (admins only, every person), the stored-size line without text, diagnostics |
| `tests/hub/test_inbox_sensor.py` | the unread sensor per person: state and attributes, no text, a person who appears, leaves or comes back, a restart, a renamed person entity ID |
| `tests/hub/test_inbox_messages_store.py` | the store part of messages between people (Phase 23): sender, Sent items with recipients and no read state, views, lifecycle, retention, cap, damaged rows |
| `tests/hub/test_send_message.py` | `heads_up/send_message` and its lists: sender from the connection, no sender field, refused users and switch, channels and skipped report, Sent item, rate limit, no text in the Message Log and diagnostics, the setting |
| `tests/hub/test_inbox_websocket.py` | the inbox commands: own items only (also for an administrator), a user without a person, paging, unread only, read, read all, delete, clear, the live subscription |
| `tests/hub/test_inbox_channel.py` | the inbox channel (Phase 22): delivery to persons and audiences, no phone needed, update, end, acknowledge, dismiss, snooze, reminders and escalations, the reminder setting, Quiet hours with and without channels, restart, parity for rule messages |
| `tests/hub/test_stats_recording.py` | what the engine records: created, rule and action sources, deliveries, quiet holds by policy key, acknowledgement time and avoided escalation, reminders, snoozes, dismissals, ends, summaries, a fault does not stop a delivery |
| `tests/hub/test_panel_stats.py` | `panel_stats` periods, buckets, the four numbers, matrix, sources, clear history, admin only |
| `tests/hub/test_panel_registration.py` | no entry by default, entry added and removed with the option without a restart, panel config (element, hashed module, base and version), unload and reload, shell and page served and cached, setup flow toggle (on by default, can be off), options form switch |
| `tests/hub/test_panel_settings.py` | the two commands are admin only, read, write (options kept, trace resized live, range refused), hub switch, people summary |
| `tests/card/panel.test.js` | navigation (groups, pages, path, second row, URLs), texts in every language (keys and placeholders), Settings functions (problems, changes, labels) |
| `tests/hub/test_card_acknowledgement.py` | payload fields without and with a policy, after acknowledging (first name, count, button gone), first word of the name, two people in order, a user without a person, a viewer who is not a target, a rule message, the subscription |
| `tests/hub/test_persistent_channel.py` | create with the id `hu_<id>` and title, update replaces, dismiss on clear, expiry and condition end, a user's dismissal leaves the bell alone, waiting message, restart (no duplicate), stale entry dismissed at startup, missing and failing service, target refused, rule message through an escalation |
| `tests/hub/test_popup_channel.py` | delivery per person with a user, payload and style per severity, `off`, no user, dismiss and snooze per user, end, update, quiet card, Acknowledge flag, restart, audience, rule message through an escalation, config command (and hub off), subscription events |
| `tests/card/popup.test.js` | queue order, current message, style, focus rule, buttons, texts per language (vitest) |
| `tests/test_frontend.py` (loader) | loader registered and removed, under 1 KB, loader and popup module served with cache headers |
| `tests/hub/test_speak_alexa.py` | Alexa Devices players: announce entity, speak as second choice, failure without one, no engine needed, volume put back |
| `tests/hub/test_speak_channel.py` | each speaker kind's service, volume never set, text order and shortening (option), groups, cooldown (and zero), update not repeated, nothing on clear, quiet skip, failures and reasons, engine choice, queue on a plain player, rule message through an escalation |
| `tests/hub/test_policy_summarize.py` | hold (hidden, not pushed, not counted), one summary per recipient and channel with only their messages, banner summary, highest severity, cut at ten, resolved marking, nothing held sends nothing, interval from the first held message, Get through keeps messages out, Holds these anyway, release when an entry starts to fit, daily time, restart (held and overdue), quiet hours, 24 hour lifetime, summary not held or escalated, policy deleted releases, `policy: none`, changed or unchanged update, rule message, text per language |
| `tests/hub/test_policy_acknowledge.py` | Acknowledge button only with a policy, press on the push, banner stays, idempotent, unknown message, rule messages (tag `rule`, reset when the condition flips), usage lookup |
| `tests/test_frontend.py` | module URL with `?v=<version>-<file hash>` registered, changes with the file, removed on unload (the URL that was added) and added on reload, file served at `/heads_up/heads-up-card.js` |
| `tests/card/heads-up-card.test.js` | `normalizeConfig` (all options), `sortBanners`, `visibleBanners`, `controlsFor`, `retryDelay`, `relativeTime`, `collapse`, `emptyView`, `resolveColors`, `colorParts`, `swipeOutcome`, `clearableIds` (vitest) |
| `tests/hub/test_policy_lanes.py` | every fitting policy acts (no order), Not for over For, From watch rule, links (on, off, deleted), named and manual policies, band entries for everyone or some people and adding up, page order by lanes, converted links equal "only the first" for every message and switch state, 2.4 entries moved at start, mode and order commands gone, check list keep and change |
| `tests/hub/test_policy_convert.py` | `convert_v3`: overlap and cover, the 1.x order as Not for, never acts (also for a policy that was off), links only for severity-and-tag above, mode `all`, manual and disabled policies, critical settings to the entry Critical, Holds these anyway and Not for Critical on Presence |
| `tests/hub/test_policy_matrix.py` | the decided cells O1 to O12 of the interaction matrix: escalation resend, no Fallback after Deliver, summaries to Deliver's recipients and Fallback after an empty summary, band release from summaries and quiet holds, escalation held or unreached for Needs attention, page warnings |
| `tests/hub/test_policy_only_if.py` | Only if on holds and senders, unknown state, release when it turns false (also after a restart and when it changed while stopped), guests through Presence, one rhythm per channel with own counts, Faster while, Runs alongside, an escalation that waits for its Only if, a band entry whose Only if turns true |
| `tests/hub/test_policy_checker.py` | `heads_up/policy_check`: admin only, the leak-at-night scenario with `by` and `through`, the 24-hour plan with what holds each step, chosen presence, a band entry that is off, a watch-rule source, the audience by key; nothing sent or stored |
| `tests/hub/test_presence_policy.py` | Presence: 1.0 Away converted with its behaviour, hold and release per recipient, drop in the zone, another zone, send anyway after the wait, household rule for speech, a short return within the delay releases nothing |
| `tests/hub/test_rule_audience.py` | a watch rule with an audience shows its banner to the audience's people, an empty audience shows it to nobody, audience and people together are refused |
| `tests/hub/test_identity_migration.py` | names stored by earlier versions become keys once, timers kept, backup written once, unknown names kept and reported, an entry of a newer version is not set up |
| `tests/hub/test_inspect.py` | `heads_up.get_trace`, the stored trace across a restart, policy switch attributes, diagnostics without addresses and texts, entity IDs of policies and audiences in the panel |
| `tests/hub/test_push_level_defaults.py` | default push levels for new setups, existing setups keep theirs |
| `tests/hub/test_shared_screen.py` | shared screens and fixed places: audience membership, occupancy, Presence holds that cannot end, Fallback and failure events, dismissal, the recipient form, who an audience leaves out |
| `tests/card/shared-screen.test.js` | the Recipients editor for screens and fixed places, the left-out list, strings in four languages |
| `tests/hub/test_severity_passive.py` | `success` read as `passive` in calls, stored messages, options, policies and rules |

## Notes

`make check` runs lint, types, pytest, docs-check and `make test-card`. CI (`.github/workflows/ci.yml`) runs python checks, the same pytest on the minimum tested version HA 2026.9.4 (`python-ha-2026-9`; locally: `.venv-ha` with `pytest-homeassistant-custom-component==0.13.367` and `home-assistant-frontend==20260826.7`), the card tests (`npm ci`, vitest); `.github/workflows/validate.yml` runs hassfest (with checkout) and the HACS action on push, pull request, daily and on demand. The repository is on GitHub (private); the first workflow results have not been read yet.

HA logs an `ERROR ... Unauthorized` line when a non-admin calls `heads_up/admin_clear`; that is HA's `require_admin` behaviour, not a failure.
