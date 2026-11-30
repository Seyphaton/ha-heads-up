# Plan: recipients without a location (Phase 25)

Status: approved on 2026-11-30 (D-316), built on `feature/shared-screens` (D-317). The problem statement was read from the code before the build. What was built: `docs/DESIGN.md` §31.

## Problem
- A shared screen (a person with a Home Assistant user and no tracker) has the state `unknown`.
- Presence audiences skip it for every severity but `critical`. For `critical` it is in both At home and Not home (`hub/resolver.py`, `_presence_member`).
- A built-in audience can only be narrowed (D-257): "Leave out" and "Only these persons". Nothing adds a person.
- Cause: one source, the person's location, answers three different questions.
  - Where is this recipient?
  - Is a human there?
  - Did a message reach a human?

## Workaround today
Recipients, the person, Where this person is, Home: choose an input boolean that stays on (D-220). It puts the screen into At home. It also counts the screen as a human at home, so:
- Last to leave and First home never name anyone, because the house is never empty.
- A speech Presence policy "nobody is in Home" never applies.
- The At home sensor is always on.

## Proposed structure

### 1. One place answers presence
`where(person, zone)` returns inside, outside or unknown, plus the source and whether it can ever change. `occupants()` returns the humans who are home. These replace the direct calls to `is_home` and `in_zone` in the resolver, the presence tracker, the Presence policy, `_persons_at_home`, the reach table and the panel data. First commit, no change in behaviour.

### 2. The recipient says what it is
- Person (default): as today.
- Shared screen: is at a fixed zone (Home unless changed), and is not a human.

For any recipient, each zone also offers "Always here" and "Never here" next to Home Assistant and an entity, so no helper is needed.

### 3. Rules for a shared screen
- In At home and zone audiences of its zone, never in the opposite ones, also for `critical`.
- Never Last to leave or First home. It does not keep the house occupied.
- Does not count in the speech household of a Presence policy.
- A delivery to it does not count as "somebody was reached" for Fallback.
- Acknowledge on it stops escalation and reminders, as for a person.
- A channel it does not accept is left out without a skip that fires `heads_up_delivery_failed`.
- It does not have to dismiss a message before the message leaves the Overview.
- A Presence hold that could never be released is not applied; the delivery goes out.
- Stays a recipient of messages between people; gets no speech copies in the inbox.
- Default channels: banner and popup.

### 4. Say why somebody is missing
The Audiences page lists the persons left out with the reason ("location unknown", "receives nothing") and a link to the recipient. Today only the Message Log shows it. The behaviour for an unknown location stays as it is.

## Edge cases

Covered by sections 2 to 4:
- Screen without a location; always-on helper side effects.
- Presence hold with no maximum wait for a recipient that never moves: held until the message ends.
- A popup to a screen marks the channel reached even when no person is there, so a Fallback stays quiet.
- A popup counts as sent although no browser may be open. Not fixed here.
- A push to At home reports the screen as failed (`channel_not_accepted` or `no_usable_device`).
- The screen's user never dismisses, so a message stays on the Overview.
- Speech copies in All notifications go to everyone at home, which would include the screen.

Real persons:
- Unknown for a while (flat battery, restart, unavailable entity): skipped silently for non-critical, in both opposite audiences for critical.
- At home reads the raw state, while Last to leave waits for the presence delay, so a flapping location changes membership at once.
- The entity chosen for a zone is deleted: the person turns unknown. Check whether a warning exists; add one if not.
- A banner's audience is fixed when the banner is created, so a later arrival does not see it (D-131, by design).
- A limited Last to leave looks at the whole house, not the chosen persons (documented).

Accounts:
- A person without a Home Assistant user gets no popup and never sees a targeted banner.
- A Home Assistant user without a person sees only banners without a target. Recipients that are not persons (D-088, D-091) stay out of scope; create a person for the screen.
- Guests without a person are in no audience.

## Decided (D-316)
- Shape: each recipient is a person or a shared screen; any recipient can set a zone to "Always here" or "Never here".
- Fallback treats a message that reached only shared screens as having reached nobody.
- Acknowledge on a shared screen stops escalation and reminders.
- Unknown location of a person: behaviour unchanged, the panel shows who is left out and why.

## Details confirmed with the approval
- A call that names only a shared screen: reaching it counts, so Fallback stays quiet. The Fallback rule applies to screens that came in through an audience.
- Everyone and fixed person lists include screens; Admins follows the Home Assistant user as today.
- Reminders to a screen follow the policy as for a person.

## Steps
1. Presence resolver refactor with tests, no change in behaviour.
2. Profile fields (optional keys, no migration), both forms, validation, diagnostics.
3. Audience membership and occupancy.
4. Delivery rules: Fallback, failure event, holds, dismissal.
5. Panel, translations (four languages), "why missing".
6. Docs, DESIGN section, decisions, CHANGELOG.

## Blast radius
Restart needed. Notification path touched. Changes who gets a message and what the panel shows, only for recipients set to a new value. Audiences are shared by actions and watch rules, so parity (rule 9) needs no exception. An older version ignores the new keys and drops them when it saves the profile (to verify).
