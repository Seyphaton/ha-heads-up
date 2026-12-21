# Plan: Phase 13 (history) and Phase 14 (one rule, many entities)

Planning (D-322). Phase 13 is built (D-324, DESIGN §32). Phase 14 is designed (D-325, DESIGN §33) and not approved for building; where this file and DESIGN §33 differ, DESIGN §33 applies.

## Phase 13: history that survives a restart

### What exists today
| Data | Survives a restart | Holds |
|---|---|---|
| Activity history (`heads_up.stats`) | yes, 24 months | counts only |
| Delivery trace | yes | last 500 delivery decisions |
| Personal inbox | yes, 12 months by default | text, per person |
| Recent messages (Message Log) | no | last 100 messages |
| Activity log (acknowledged, dismissed, snoozed, ...) | no | last actions |

The gap is the last two rows. Viewers already have a history card: the inbox.

### Proposal
- One new store for recent messages and the activity log, saved with a delay (as the history store does).
- At start, mark listed messages that no longer exist as ended, so nothing looks active by mistake.
- Keep the existing size settings. New setting: delete entries older than N days (proposed default 30, 1 to 365).
- Message Log filters: date range, severity, source (rule or call), state (active, ended, acknowledged), channel, and text search. The existing audience filter stays.
- Clear history also clears this store. Diagnostics list sizes, never text.
- Messages between people stay without text.
- Privacy change: message text is then in `.storage` and in backups. Update `SECURITY.md`.
- No new card. The inbox card covers viewers.

Blast radius: restart needed; delivery path not changed; the Message Log and Overview show older entries.

## Phase 14: one watch rule, one banner per matching entity

Reopens D-057. D-100 froze watch rules to avoid copying automations, so record why that changes.

### Rule form
- "Watch": one entity (as today), a template (as today), or several entities.
- For several entities, "Show": one banner per entity, or one summary banner (chosen per rule).
- Several: entity ID pattern (`sensor.*_last_seen`), label, area, device class. Filled filters must all match. Plus an exclude list.
- Preview in the form: "Matches 23 entities".
- Message placeholders: `{name}`, `{state}` per entity; `{count}`, `{names}` in a summary.

### A missing operator
`*_last_seen` sensors hold a timestamp. No operator can say "older than 24 hours", so a pattern alone does not solve the community case.
`for` does not help: it times how long a condition has been true from when Heads Up first sees it, not the age of the timestamp.
Proposal: operator `older_than` with a duration in minutes, hours or days. It reads the timestamp, so it survives a restart. Parity (rule 9): `heads_up.notify` conditions get it too. To confirm: the maintainer asked for "some kind of for xx minutes".

### Banners: one per entity
- ID per match from rule ID and the entity registry ID, so a renamed entity keeps its banner.
- Dismiss and snooze per match. Today rule dismissals are lost on restart; with 30 banners all come back. Proposal: store them.
- Limit per rule (50), with a Needs attention entry when it is exceeded.
- The set updates when entities, labels, areas or devices change.
- Rule banners do not count against the stored-message limit.

### Banners: one summary
- One banner with the ID the rule has today. It shows while at least one entity matches.
- Proposal: an entity that newly matches brings back a dismissed or snoozed summary.
- Pushes follow the one banner, so a summary rule sends no burst.

### Places that assume one banner per rule
`manager.sync_rules` and `_apply_rule`, the rule names and "shown now" count in `hub/panel_data.py` and `hub/panel_config.py`, the history source key (count by rule, not by match), the policy checker, the rules page.

### Risk: many pushes
A policy that adds push to the tag `rule` would send one push per match. Saving a rule that matches 30 entities would send 30.
Proposal: matches that are already true when a rule is saved appear silently (as at startup, D-058). Later matches notify one by one, within the existing limits.

Blast radius: restart needed; notification path touched; changes what dashboards show.

## Order
Phase 13 first: smaller, and it does not touch delivery. Then Phase 14.
