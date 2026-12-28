# Open questions

## 2.0.0 design (branch `release/2.0`, 2026-11-18)
- Policy redesign AB decided (D-224); design set in `docs/dev/policy-redesign/` (fact sheet, stories, designs, reviews, comparison, reviewer scores), mockup `docs/dev/mockups/policy-redesign-a.html`.
- Designed 2026-11-19: `docs/DESIGN.md` §25 (model, rules, stored shape, conversion and check list, checker and history, panel, wording, build checklist); scope, promise lines, downgrade and build plan in D-234.
- Resolved 2026-11-21 (§25.16): the higher major version (N-109), the Only if editor (entity and state, other conditions read-only), Only if across a restart (two tests, start check added), the checker's cost (at most 6.6 ms with 30 policies); promise lines are on the long list (D-241).
- Open before releasing 2.0.0: real-device checks (the hub list below and section 1.1.0, plus a Get through push that rings for one person and stays quiet for another on real phones); the panel at phone width, in the light theme, with the keyboard and a screen reader; the French and Spanish Policies page call policies "règles"/"reglas" in places, the word of watch rules.
- Done 2026-11-20: `release/1.1` merged into `release/2.0` (D-231); the section "1.1.0" below now belongs to 2.0.0.
- Decided 2026-11-20: the cells O1 to O12 of `docs/dev/policy-redesign/04-interaction-matrix.md` (D-235); each row of the matrix becomes a test in the build phase.
- Done 2026-11-21: the interactive policy help is the panel page "How policies work together" (Help, and a dialog on the Policies page).
- Not in 2.0.0 (D-234): editable notify presets, per-channel targets in `notify`.

## Card follow-ups (found in Phase 4)
- Checked 2026-10-27 in the browser pane (admin, dev HA 2026.9.4, 375×812 emulation): both layouts at phone width, Enter on a tappable banner, keyboard use of the snooze button and its choices (Enter, Escape, focus), right swipe with a mouse and with synthetic touch pointer events. Banner buttons wrap to a second line at 375 px; text buttons are 40 px high, the icon buttons 48 px.
- Not checked: `show_all` with a banner targeted at another person, Space on a tappable banner, screen readers (only the DOM was read: live regions, hidden severity labels, `aria-label`s), swipe on a real touch screen (R-10; `touch-action: pan-y` is untested), and the card editor inside HA's own card dialog (only as a floating element).
- Contrast of custom `colors` is not checked by the card (D-048); a contrast hint in the editor is an idea, not planned.
- `clear_all` always dismisses without a confirmation (D-048). A `confirm_clear_all` option is an idea for shared wall displays.
- N-14 was checked on one layout (one grid section, 1280×800). Other column counts are not compared.

## Before the first release
- Maintainer reported on 2026-10-26: CI is green, the repository is public, the integration runs on their own Home Assistant, and no other HACS integration uses the name "Heads Up" (checked by the maintainer; this supersedes the partial check in N-48).
- Read from the public GitHub API on 2026-10-27: description and topics are set, issues are on, the license is MIT, releases `v0.1.0` to `v0.3.0` exist. Private vulnerability reporting cannot be read without a login (the security page shows a "Report a vulnerability" button). The pull request to `hacs/default` (number 12746) is open in the review queue with one bot comment, no requested changes and a clean merge state; the bot asks submitters not to comment on it.
- Not checked: the HACS install steps in the README after "Add" (download step) against the now public repository; private vulnerability reporting (`docs/dev/RELEASE.md` step 5).
- The README has eight screenshots. A GIF of a banner disappearing is not planned (maintainer, 2026-10-27); a produced video is on the deferred list.
- Resolved in H10 (2026-11-02): mypy, the tests and the dev HA run on 2026.10.4; 2026.9.4 stays in CI (D-123, N-91, N-92).

## Resolved
- Card design follow-ups (compact one-liner, time, title, `show_severity`, severity colors and `colorize`, clear all, swipe, collapsed items, empty message): built in Phase 7 (D-048, D-049, N-49 to N-51).
- N-42 (card missing after a restart): cause found, not fixable in the integration; documented (D-045).
- Corrupt storage behaviour: D-044, `tests/test_storage_corruption.py`, N-45.
- Sections-view gap for an empty card (N-14): none with `display: none` (D-040).
- `hass-action` for tap actions and `confirmation` (N-38, live check) and WebSocket re-subscribe (N-39, N-40, D-041; live restart check).
- Person `user_id` changes while banners target it: re-filtered on every change of a referenced person's `user_id`; a removed person matches nobody (Phase 3, `tests/test_people.py`).

## Deferred ideas (out of MVP scope)
- Popup/modal for critical banners (D-018).
- Event-based banner creation; mirroring persistent notifications as banners (D-022).
- Template and full HA condition syntax for `condition` (D-005).
- Absolute `expires_at` input (D-024).
- Per-severity binary sensors (D-013).
- Other channels under the Heads Up name: toasts, popups (D-004).
- A produced demo video of the card and the banner lifecycle (long list, maintainer 2026-10-27).
- Promise lines on every policy card ("Kept", "Bent for … by …", "Never acts"), computed by playing a week through the policies (`docs/DESIGN.md` §25.11). Status: unclear, not needed now (long list, maintainer 2026-11-21, D-241). Test policies and Needs attention answer the same questions on request; revisit only if users ask for it.

## Phase 8: watch rules
- Label-based watching (a label on an entity adds a banner with its name): not built (D-057).
- Not verified: the rule form in Home Assistant's own UI (wording of "Add watch rule", the multi-value State field, entity pickers; the flow ran through the REST API only), `show_all` rendering of an inactive rule banner, the rule banner layout in the compact layout and at phone width.
- A rule whose watched entity is also one of its `people` entities is not tested.

## Phase 9: condition operators
- Not built: `matches regex`, `at_least`/`at_most` (inclusive single bounds; `between` covers the inclusive case; dropped in D-066), comparing two entities. "For at least N minutes" is built (D-066).
- Verified in the browser pane (admin, dev HA 2026.9.4, 2026-10-25): the rule form shows the Condition dropdown and the description without a translation error. Not verified: submitting a rule with an operator in the UI, 2026.10, `make dev-smoke` with an operator rule.
- A numeric `state` such as `25` is stored as text `"25"` in an action condition; compared as a float, so `"25.0"` and `"2.5e1"` also work. Not tested with locale decimal commas (a value `"25,5"` is not a number).

## Phase 10: `for` and template conditions
- Not verified on the dev HA or in the rule form UI: the "Condition must hold for" field (duration selector wording, validation message), a real wait over several minutes, a template condition through the REST action. `make dev-smoke` was not extended.
- Templates in watch rules are not built (maintainer scope: `create_banner` only).
- A `for` wait continues after a restart and counts the downtime as true (D-323). Not checked on a running instance with a slow integration.
- A downgrade to a version without `condition.template` fails to load stored banners with a template condition (DESIGN §19.3).

## Phase 11: empty operators
- Not verified in the rule form on the dev HA: the blank State field, the new operator labels, saving a rule with `not_empty`.
- Not built: a trigger for the moment a value changes (conditions describe a state, not a change).

## Roadmap candidates (maintainer-chosen order, none approved yet)
- Phase 13 built on `feature/message-history` (D-324).
- Steps 14a (D-326) and 14b (D-329, the summary banner) are built. Not checked on a real phone: the push when a new entity joins a shown summary (it replaces the earlier push of the same tag). Not checked on screen: the label and area pickers, the warnings and the German, French and Spanish texts. Editing a rule does not update the text of its open entries in the Message Log, as for one-entity rules.
- Phase 14 candidate: watch rules by entity pattern, label, area or device class (reopens D-057); one banner per match or a summary, chosen per rule (D-322). Plan for this and Phase 13: `docs/dev/roadmap/PLAN-history-multi-rules.md`.
- Phase 15 (design only, branch `design/notification-hub`, not merged): notification hub. Decisions D-075 to D-082, full record in `docs/dev/HUB_DESIGN.md`. Open items are listed under "Phase 15: notification hub" below.
- Adoption candidates: translations, HACS default review feedback, repository settings and topics (`docs/dev/RELEASE.md` steps 3 to 5), the unchecked items listed above.
- Parked: mirroring persistent notifications as banners (D-022), low value for the maintainer.

## Translations (D-071)
- The German, French and Spanish texts need review by native speakers. Checked: HA loads all three files (`frontend/get_translations`), the card shows German on the dev HA. Not checked: the options flow and the rule form in each language in HA's UI, long texts in the narrow card editor.
- `tests/test_translations.py` and a vitest case check that every key and placeholder exists in each language.

## Phase 12: buttons and snooze
- Not verified: swipe on a real touch screen, screen readers, the options flow and the rule form in Home Assistant's UI (only through the flow APIs in tests), Home Assistant 2026.10. Phone width, the compact layout with the snooze row and keyboard use are checked (see the card follow-ups above). Checked in the browser pane (admin, dev HA 2026.9.4) with a mouse: snooze button and row, a choice hides the banner in every card, a button with `dismiss`, right swipe opens the row, left swipe dismisses.
- Not tested on the dev HA: pressing a button with an `action` (navigation, confirmation), a global snooze with a second user in the card, a snooze ending in a real wait.
- Not built: a snooze choice entered by the viewer, an event when a snooze ends, a way to end a snooze early from the card, snooze state of rules over a restart (D-069).
- A button's `action` runs with the viewer's permissions in the card, so it does nothing for a client that is not a card (D-070).

## Card registration (D-072)
- The fix is not confirmed on the maintainer's iPhone: it needs a release, an update of the integration and several reopens of the dashboard in the Companion app. If the error still appears, the next steps are a loader that retries under a new URL and a look at the frontend source for the registry swap.


## Phase 15: notification hub (design only, on branch `design/notification-hub`)
- Dedicated API design session before any implementation: which actions and arguments exist; one generic notify action versus per-channel actions like `create_banner`; how a caller names a policy, audience and channels (create_banner takes no channel argument, D-077).
- Shape of per-channel content overrides (for example text for speech).
- Popup area recipients and how a dashboard session learns its area: not in v1 (D-091); revisit later.
- Technical, proposed in the design for review: push identity with an install token, a delivery ledger store, a transition seam in the manager (the manager has no event for every moment a message becomes visible).
- Whether the unit is called "message" in docs and API, while `create_banner` stays.
- The admin panel under the no-build-step rule (D-021): serving and build approach.
- HA facts checked from source and docs on 2026-10-29 (N-61 to N-68). Still unverified: the person to Companion device mapping (N-64), the exact notify service name pattern on a device, the user in the action event context, announce and volume restore behaviour per platform, the same facts on 2026.10, a second extra JS URL, behaviour of an older version with an unknown subentry type.
- README material for later: problem statement, vocabulary and end-to-end journeys in `docs/dev/HUB_DESIGN.md` (marked).
- Build phasing is delayed until the design is final. Hub status (build or not, §1 non-goal) is undecided.
- Conditions in the hub need their own design session (levels: lifecycle, trigger, policy gate, step gate, channel or recipient gate; shared schema; named conditions; behaviour when a condition flips during escalation). See `docs/dev/HUB_DESIGN.md`.
- Policy steps may add channels and audiences (escalation, fallback); wording of "primary channel" in `notify` to settle in the API session.
- Panel: registration is \`panel_custom.async_register_panel\` with \`module_url\` and \`require_admin\` (N-69); \`require_admin\` only hides the sidebar entry, so the panel's WebSocket commands check admin themselves. Still unverified: the web component contract, whether \`panel_custom\` must be in the manifest, a dev check. Whether the recent-messages list is stored (links to the Phase 13 history candidate).
- Idea, not planned (D-099): named conditions as reusable hub objects and an optional "only if" on a policy (examples: guest mode on, alarm disarmed, freezer temperature above a limit for 10 minutes).
- Watch rules are frozen (D-100). Ideas: a "watch an entity" blueprint as the no-YAML path for new setups; whether a custom integration can ship blueprints (unverified); deprecating rules later with a migration.
- Hub design: the open items about summary details, default delivery and precedence are closed (D-106).
- H0b (2026-10-30) checked more facts (N-75 to N-80): announce and volume per platform, the custom panel contract, device renames, the Android action event, blueprints (an integration cannot ship them). HA facts checked earlier on 2026-10-30 (N-70 to N-74): notify service names, person to device path, action event context, blueprints (not covered by the docs read), 2026.10.4 for the read files. Still open: announce and volume restore per platform, whether an integration can ship blueprints, the custom panel web component contract and manifest listing, and a run on the dev instance with a fake mobile_app registration.
- Follow-up (maintainer, 2026-10-31), decide after trying the integration: move audiences, recipient groups, recipient profiles and policies out of config subentries into one integration-owned store (`heads_up.hub`) written only through an admin-only API, so a delete that would break a reference can be refused with the list of users, ids stay stable on rename, and watch rules remain the only subentries. Cost: the subentry flows of H2 and their tests are replaced, and the panel (H9a, H9c) becomes the only editor, so the panel registration check (N-77) moves to the start of H9a with an options-flow menu as the fallback. Nothing has shipped, so no migration is needed if done before release. Trigger: how often a deleted audience or group breaks a policy in real use (D-111).
- Test send "what if" time (D-120): preview a call as if it were another time of day. It would need the Quiet hours stage to take a time from the dry run. Not planned.
- Hub build plan and all open and proposed values: `docs/dev/hub/ROADMAP.md` and `docs/dev/hub/DEFAULTS_AND_PROPOSALS.md`.

## Hub: checks that need real devices (H10, 2026-11-02)
- Every hub check ran against stub devices (rule 2). Not verified on real hardware: Companion app pushes with buttons, tag replacement and `clear_notification`; the iOS critical alert and the Android alarm channel (silent mode, Do Not Disturb, `priority` and `ttl` on an idle phone), the clipped buttons on Android; a press on Acknowledge, Snooze or Dismiss coming back as an event; speech through `assist_satellite.announce`, `tts.speak` and `media_player.play_media` on real speakers; popups on a wall tablet; the panel on a touch screen.
- Not verified: a screen reader on the panel and the popup, and the German, French and Spanish text of the panel on screen.

## Capabilities for fanning one message out (D-124, 2026-11-03)
- Mail channel: how a recipient maps to a mail target (profile field or the call), which notify service it calls, and how a failure shows in the ledger.
- Late button presses: whether the button stays on the phone after the push is cleared; if not, which messages need a different lifetime.
- Delivery-failure event: name, payload and which outcomes fire it (no audience, failed, rate limited).
- Conflicting policies (two escalations, Away against a fallback to an audience, quiet hours against a deliver policy): needs a dedicated design session before channels and targets taken from the message are built, and to settle whether a named manual policy adds to the automatic ones (D-145, D-146, maintainer 2026-11-04). The design session started on 2026-11-04.
- More simple interaction behaviours beyond "all that apply" and "only the first" (D-148, maintainer 2026-11-04): to be checked in a later session, together with how the choice appears in the introduction.
- `heads_up.clear_notifications` removes whole messages (D-158). Ideas: take a message back from chosen channels only while it stays alive on the others, and clear for chosen audiences or recipients (the engine already clears one channel for one person on a dismissal). Deprecating `create_banner` in favour of `notify` is a separate decision.

## Editable notify presets (maintainer, 2026-11-05)
- Idea: a second, simple call next to the expert `notify`, based on presets (a "notification type") that the user edits in the panel: channels, severity, policy, dismiss and snooze behaviour, optionally recipients. The call changes only content (title, message, spoken text, image, tap action). Shipped starters (for example Critical, Info, Reminder) and a type name in the call. Open: fixed or editable types, whether recipients belong to the type, whether `id`, `tag` and `condition` stay in the simple call, one action with a `type` field or one action per type, parity with watch rules (rule 9). Review first the cheaper simplifications of `notify` (single recipients field, optional `channels`, sections in the form); the presets only if those are not enough.

## Per-channel targets in notify (maintainer, 2026-11-05)
- `to` (one target per channel) is hidden from the action form and the docs (D-185); the schema still accepts it for Test send, tests and stored messages. Pick it up later. Scenarios that need it: a banner open to everyone on a hallway tablet while only some people get the push; a popup for the household and a push for the owner; mail for someone without the app while the others get push and banner; speech to speaker groups or areas (`speakers` is a speaker picker). Many of these can also be solved by policies (Away, Fallback, Escalation). Options: show `to` again behind advanced mode (the `advanced` flag of `services.yaml` is not verified), or let the shared fields apply to push, popup and mail only, with the banner open unless named.

## Review of a production migration (maintainer, 2026-11-09)
- `last_to_leave` is empty for `presence_debounce_seconds` after the last person leaves, because the tracker still counts them as home. A "person left" automation that calls the audience at once reaches nobody. Idea: count a person whose state is already `not_home` and whose departure is pending. Not planned yet.
- `condition` takes one entity or one template. Several entities with all or any are open; a template does it today.
- Idea: a notice at the first start after an update from 0.4.0 or earlier that lists the removed `wait_for_condition` and the required `severity` of `notify`. Today the Repairs issue `wait_for_condition_removed` appears on first use of the old field (D-192). The log of last actions and the recent messages are still memory only (D-194).
- Renaming a policy leaves its old name in watch rules and stored messages, and ends the timers of running escalations and reminders (D-197). Idea: rename the name in rules when the policy is renamed, or store the switch ID instead of the name. Not planned.


## Rename-proof identities: left out of the phase (2026-11-10)
- Disabling a policy ends its running escalation and reminder (`policy_gone`). Intended, but it is the same reason code as a deleted policy; the design splits the codes (`policy_disabled`, `policy_deleted`) and keeps the behaviour.
- `{name}` in a rule message with no entity is the rule name, so renaming the rule changes the text. Left as is; a user who wants fixed text writes it.
- Trace, activity log and recent messages keep the names of their time. No rewrite.
- A notify service renamed in another integration (`mail_service`) can only be reported, not repaired.
- A hand-written call that names an area by name works until the area is renamed in Home Assistant; the stored form is the area ID.
- Whether the property-style rename test should also run against the dev instance (real entity registry) and not only unit fixtures.

## 1.1.0 (branch `release/1.1`, built 2026-11-19)
- Built and checked on the dev instance (D-225). Not verified on real hardware: the Sonos clip volume (`extra.volume`, N-105), volume restore and the speech estimate on other announce players, Presence with real GPS presence, push and popup with an overridden severity label and color on phones and a wall tablet.
- "Only if" on policies and guests through it (D-209, D-216) are not in 1.1.0; they come with the policy redesign of 2.0.0. 1.1.0 keeps the 1.0 policy modes, so a speech Presence policy under "only the first" competes with other policies for the same message (D-210).
- The household audience of a speech Presence policy is a persons audience or everyone; presence audiences (At home and the others) are not offered there.
- Custom severities (more than the four) are not built (D-222).
- Snooze and unsnooze as actions for automations: not in 1.1.0 (maintainer, 2026-11-18).
- Push snooze uses only the first snooze option (D-142); more snooze buttons on a push are not planned.
- Audience usage (D-227) is counted apart from the stored Message Log (D-324); a rename or clear of one does not change the other. Whether to derive the usage from the log is open.
- Before the 1.1.0 release: the release steps in `docs/dev/RELEASE.md`, the version in the manifest and the CHANGELOG date.

## Overview redesign (plan of 2026-11-21, D-244)
- Tips on the Overview ("a rule sent 38 info messages this week, a summary would bundle them"): left out of Phases 18 and 19. They need rules that decide when to suggest what, and real history to test them on. Candidate first rule: a watch rule or call with many info or passive messages a week and no Summarize policy covering it.
- The line "the last critical message was acknowledged N ago" on the status card: left out of Phase 18 because the activity log is memory only. Phase 19 can read it from the history store.
- Passive looks like Info in most cells of the table "What would a message do right now?": the rules the code states differ little for them. Revisit if a Passive-specific rule appears.
- The tour's Create sets the critical push level to `critical` as a side effect (`hub/welcome.py`). The tour text could name it; not decided.
- Real-device checks for the Critical push (iOS critical alert permission, Android alarm channel) are open as before.
- Phase 18 and 19 are checked in the browser pane only. Open: the first-launch placeholder cards on screen, German, French and Spanish text of the Overview, the tour and the history, keyboard and screen reader use, touch, real phones.
- The history does not record the push level a message was sent at: the push channel does not report it. Add a hook if the Activity card should show it.
- "The last critical message was acknowledged N ago" (status card) can now be built from the history; not done.
- The history writes at most every 60 seconds; a restart can lose the last minute of counts. Check on a busy household whether that is acceptable.
- Calls that set a new ID for every message are grouped as "Other calls" in Top sources after 60 IDs a day; a different identifier (the automation's entity ID) would need a field in the call.

## 2.1.0 richer push (scoped 2026-11-23, D-255, D-256)
- Left out on purpose: timeout (a timed `clear_notification` would give iOS the same behaviour; not chosen), persistent, lock screen visibility (Android `secret` hides the whole notification; not chosen), vibration, LED, Android Auto, spoken push, iOS badge, `alert_once`, `presentation_options`.
- Automatic live mode (`live: auto`, tag, title, chip text and clearing set by Heads Up) was offered on top of the entity-bound progress and not chosen.
- No percentage fallback for devices without Live Updates or Live Activities (live only).
- Not checked on a device: an iPad or a Mac after D-295.
- Not checked on a device: the icon and bar color of an iOS Live Activity, and whether an update with a new color changes a running one (D-294, N-124).
- After a restart, Show path of a conditional message from an action still includes earlier appearances: the start of the latest one is kept in memory (D-299).
- Not checked on a device: silent updates of an iOS Live Activity, how long iOS delays them, and whether they stay silent over local push (D-298, N-126).
- The push channel cannot tell which devices support live updates; unchecked on a real device.
- iOS sender icon needs a title: what to send for a message without one is open.

## Personal inbox (built 2026-11-24, D-264 to D-276, `docs/dev/inbox/PLAN.md`)
- Messages between people, later tiers (D-265): a permission matrix (who may write to whom), a per-person opt-out, replies and a lock-screen reply, pictures in a message, a `sensitive` flag. A user linked to several persons cannot send (D-283, D-285): only YAML-defined persons allow that; a "send as" choice would lift it.
- Not checked on real devices: push and popup of a person message, German, French and Spanish on screen, Android.
- `sensitive` flag: a message whose text is hidden in the inbox card until tapped, or not stored. Left out of Phase 22; item text is stored in plain text in `.storage` and in backups (`SECURITY.md`). The card option `titles_only` covers a shared screen.
- Received time per device: needs the Companion app's confirmation event (Android) and an echoed message ID; not planned.
- Speech in All notifications is listed for the people at home when it is said (D-276). That is a guess: someone at home in another room counts, someone who is home but whose presence is unknown does not. A better answer needs to know who was near the speaker.
- Copies skip the policy chain (D-275): Quiet hours, Presence and Summarize act on the real channels only. Whether the copy should also follow them is open.
- Not checked on real devices or in other languages on screen: the inbox card on a real dashboard grid and in the card picker, speech copies with a real speaker, Android.

## Messages to other people (D-265)
- Permissions: who may message whom; a per-person "no messages" setting.
- Replies, lock-screen reply (Companion text input, to verify), quick replies, pictures.
- Read receipts were declined for the first version.
- Push badge for the inbox (D-268): not built. The iOS key is `data.push.badge`; a silent update is documented as the message `delete_alert`, but how to set the number with it is not, and the app resets the badge to 0 on launch by default (N-115). Android: no documented key. Needs a device check before it can be planned.
- Summarize by channel (D-271): Summarize holds whole messages (banner and every channel). A `channels` scope needs per-delivery hold records, so a household can keep the inbox or the banner out of a summary. Today only For and Not for narrow it.

## Custom channels (D-301 to D-305, `docs/dev/channels/PLAN.md`)
- The integration page's profile form takes the destinations per person as one mapping, and its policy form names the target fields of a custom channel by their raw keys.
- Users cannot enter their own destination; only an administrator can.
- Scripts or other actions as a destination (for example buttons through `telegram_bot.send_message`).
- Not checked with a real destination: any real notify integration, a real notify entity; only the dev stubs and fakes.
- The cap per minute starts again after a restart or reload.
- Not seen on screen: the per-person screens in German, French and Spanish, narrow screens, the Help question.
- `notify_services` offers `send_message` in the mail service picker; it is no mail service.
- A Presence hold of a fixed channel (D-319) releases every held message at once on an arrival; the cap per minute then skips the rest, and a speaker may cut one announcement off with the next. Not checked on a real Alexa device. Idea: release one by one, or one summary. Not planned.

## Found while building Phase 24, not fixed
- `scripts/docs_check.py` also reads Markdown under `.claude/worktrees/`, so `make check` fails while a worktree with `node_modules` exists.
- The policy flow has no target fields for `inbox` (`TARGET_CHANNELS_WITH_FIELDS` in `hub/flows.py`), although the panel can send them for a policy that names its own recipients. Seen in the source, not tested.

## A row after a held or skipped update (D-313, read from the code, not tested)
- Reminders, later updates through a Deliver policy, the popup and the Overview status card go by the latest state of a delivery row, so they leave out a recipient who still has the earlier delivery. Open: whether each should count `earlier` rows.

## Speech delivery (D-333)
- Not checked on real speakers, and on no Alexa device: whether announce is the better entity, the longest text Alexa takes, and whether `volume_level` updates in time for the volume to be put back.
- Deliveries released from a hold are sent one by one, so satellites there still wait for each other.
- Alexa devices of the Alexa Media Player integration were not looked at.
- Steps B and C of `docs/dev/speech/PLAN.md` are not approved.

## Found while building Phase 25, not fixed
- At home and the zone audiences read the raw state, while Last to leave and First home wait for the presence delay, so a flapping location changes membership at once.
- A deleted or renamed-away entity for a zone makes the person unknown. The audience details show it; there is no Needs attention entry.
- Home Assistant's own recipient form preselects the channels of a person for a new shared screen.
- The escalation warning "reached nobody" and the Overview reach table count a shared screen like a person.
- A popup counts as sent although no browser may be open on the screen.
- A Home Assistant user without a person cannot be a recipient; create a person for the screen.
- Not checked on a real wall display or with a real location source.

