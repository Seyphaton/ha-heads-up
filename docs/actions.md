# Actions, watch rules and card

Heads Up has one main action, `heads_up.notify`. It sends one message to the channels you name. The other actions are shortcuts for common cases and the actions that take a message back. Call them from automations, scripts, blueprints or Developer tools > Actions (named Tools in Home Assistant 2026.10). Watch rules and the card follow the actions.

| You want to | Use |
|---|---|
| Send a message to one or more channels (banner, push, popup, speech, mail, bell) | [`heads_up.notify`](#heads_upnotify) |
| Show a banner on the dashboard and nothing else | [`heads_up.create_banner`](#heads_upcreate_banner), the same as `notify` with `channels: [banner]` |
| Send a push, a popup or speech and nothing else | [`heads_up.push`](#heads_uppush), [`heads_up.popup`](#heads_uppopup), [`heads_up.speak`](#heads_upspeak) |
| Take messages back, from every channel or chosen ones | [`heads_up.clear_notifications`](#heads_upclear_notifications) |
| Remove banners only (deprecated) | [`heads_up.clear_banner`](#heads_upclear_banner), [`heads_up.clear_all`](#heads_upclear_all) |
| Show a banner while an entity is in a state, without an automation | [Watch rules](#watch-rules) |
| Show the banners on a dashboard | [The card](#the-card) |

A message is what an action sends, on one or more channels. A banner is the dashboard view of a message, so every field that works for a banner is a field of `notify`. The action texts in Home Assistant say "message" for the thing and "banner" only for the card.

## `heads_up.notify`

Delivers one message on the channels you name. Calling it again with the same `id` replaces the message.

```yaml
action: heads_up.notify
data:
  id: front_door
  title: Front door
  message: The front door has been open for 10 minutes.
  severity: warning
  channels: [banner, push]
  audience: binary_sensor.heads_up_audience_at_home
```

The banner is on the dashboard for the people who are home, and each of them gets a push. When the message ends, both are taken back. Only `message` and `channels` are required.

### What the message says

| Field | Type | Default | Meaning |
|---|---|---|---|
| `message` | text | required | The text, 1–1000 characters. |
| `title` | text | none | A heading above the message, up to 100 characters. |
| `severity` | `passive`, `info`, `warning`, `critical` | required | How important the message is. `success`, an earlier name, is accepted and read as `passive`. It sets the color, the default icon and the sort order of the banner; the push level (by default `passive` is quiet, `info` normal, `warning` time-sensitive and `critical` an alarm; set on the Severities page); the popup style; and which policies fit it ([Policies](configuration.md#policies)). |
| `icon` | icon, for example `mdi:water-alert` | the icon of the severity | Replaces the default icon on the banner and in the popup. On a push it is the status bar icon on Android. With the push setting "Use severity icon & color" on (it is off by default) a push without `icon` uses the icon of its severity. On iOS it is the sender icon, which also needs a title (the title `Heads Up` is used when the message has none). Speech, mail and the notification bell do not show it. |
| `image` | text | none | A picture shown under the message on the card, in the popup and on the push: an `http://` or `https://` URL, or a path on this Home Assistant starting with `/` (`/local/door.jpg`, `/media/local/door.jpg`). Up to 2048 characters. Heads Up does not fetch or check it; a wrong path shows no picture. A picture from another host is loaded by the card, the popup and the phone, so that host learns the viewer's address and when the picture is shown. A path on this Home Assistant avoids that. Paths under `/api/` and `/media/` are signed for the card and the popup. The phone loads the picture itself, so it must reach the URL; camera proxy paths (`/api/camera_proxy/...`) work on Android only. The compact card layout shows no picture. With a lock screen setting other than `full`, the push has no picture (`image_hidden` in the trace). |
| `color` | color | the severity's color, when it is `#rrggbb` | A color as `#rrggbb` (`#03a9f4`) or, from the color picker of the action form, a list of red, green and blue (`[3, 169, 244]`). Names such as `red` are not accepted. It is stored as `#rrggbb`. It colors the banner and the popup. On a push, Android colors the notification and iOS uses it as the background of the icon, so a push without an icon and without `progress` shows no color on iOS. With `progress`, iOS uses it for the icon and the bar of the Live Activity on the Lock Screen instead; the Dynamic Island keeps its own colors. |
| `icon_url` | text | none | A sender icon: an `http://` or `https://` URL, or a path on this Home Assistant starting with `/` (`/api/` and `/media/` paths are signed for you). The banner and the popup show it in place of the icon, and the icon stays when the picture does not load. On an iOS push it replaces `icon`. A push sends it only when the lock screen setting is `full`. |
| `subtitle` | text | none | A second line under the title on the banner (not in the compact layout) and in the popup. On a push it is the subtitle on iOS and the subject on Android, sent only when the lock screen setting is `full`. |
| `progress` | object | none | A progress bar: `entity_id` (it follows that entity) or `value` (a number you set yourself), `min` (default 0) and `max` (default 100), `interval` and `auto_update`. The value is scaled to 0 to 100 percent and values outside the range stop at the ends. `interval` is the least seconds between two pushes of this message, 1 to 300; without it the push channel setting applies (default 5). `auto_update: false` stops the automatic updates: the bar is read from the entity when the call is made, so call `notify` again with the same `id` to move it. `value` and `auto_update` work only in a call. The banner and the popup show the bar. The push updates one notification in place: a Live Update on Android 16 and later, a Live Activity on iOS 17.2 and later (not on iPad); older devices show the plain message. The iOS Live Activity shows the title, message, bar and icon; the Companion documentation lists no image or buttons for it, so `image` and `actions` reach the banner and the popup but not the Live Activity. On iOS, an update with the push level passive is silent, and iOS may delay or batch it; the start of a Live Activity still alerts. Progress pushes are not held back by the push limits per minute. The title is `Heads Up` when the message has none. |
| `tts_message` | text | the title if set, otherwise the message | The text for the speak channel, when it should differ from the written message. |
| `volume` | number from 0 to 1 | none | Sets this volume on a media player before it speaks. Without it the volume stays as it is. Assist satellites and players that cannot set their volume ignore it. The volume is not restored afterwards. |
| `tap_action` | object with `action` | none | A Home Assistant action that runs when someone taps the banner (the card) or the push. Passed on unchanged. Anyone who sees the banner can trigger it; see [SECURITY.md](../SECURITY.md). |

### Where it goes and who gets it

| Field | Type | Default | Meaning |
|---|---|---|---|
| `channels` | list of channels | required | One or more of `banner`, `push`, `popup`, `speak`, `persistent`, `mail`, `inbox` and the IDs of [your own channels](configuration.md#your-own-channels) (`custom_<id>`), each at most once. |
| `dry_run` | boolean | `false` | `true`: nothing is sent, stored or recorded. The response is the plan: what each channel and recipient would get now, with the policies applied. See Response. |
| `match_policies_automatically` | boolean | `true` | `true`: policies that match the severity or tags of the message apply automatically. `false`: only the manual policies in `policy` apply, and none if there is no manual policy. Manual policies always apply. |
| `policy` | list of policy switches | none | Manual policies: they apply next to the automatic policies that match the severity and tag, whatever their own severities and tags say. Name a policy by the entity ID of its switch, for example `switch.heads_up_policy_quiet_hours`. The ID stays when you rename the policy. The policy editor shows it. A policy name as text is refused. A disabled policy is never used. In YAML `policy: none` does the same as `disable_automatic_policies: true` without a manual policy. |
| `recipients` | list of persons | none | Who gets the message on every channel that takes people: banner, push, popup, mail, inbox and [your own channels](configuration.md#your-own-channels) with a destination per person. Give either `recipients` or `audience`. |
| `audience` | audience sensor | none | A group that gets the message on the same channels. Name it by the entity ID of its sensor, for example `binary_sensor.heads_up_audience_at_home`; the audience editor shows it. An audience name as text is refused. The group is worked out when the message is sent. |
| `speakers` | list | none | Speakers, Assist satellites, speaker groups or areas for `speak`. Name a group by the entity ID of its sensor, for example `sensor.heads_up_group_ground_floor`, and an area by its area ID. Both stay when you rename the group or the area. Speech takes no audience. |

`recipients` or `audience` gives the same people on every channel that takes people: banner, push, popup, mail and inbox. `speakers` is the target of speech. Give either `recipients` or `audience`, never both.

- `push`, `popup`, `mail` and `inbox` need `recipients` or `audience`. Audience and recipient names are described in [Audiences and recipients](configuration.md#audiences).
- `speak` needs `speakers` (speakers, groups or areas). It takes no audience.
- `persistent` takes no target. The notification bell is shared, so everyone sees the entry (see [Persistent notifications](configuration.md#persistent-notification)).
- `banner` needs none. Without `recipients` or `audience`, every user sees the banner; with them, only those people see it. Recipients limit the banner to the users linked to those persons. An audience does the same with the persons it has when the call is made; a person who joins the audience later does not see a banner that already exists, and an empty audience gives a banner nobody sees.

The `audience`, `recipients`, `speakers` and `policy` of a call are checked when you call the action. An audience and a policy are named by the entity ID of their sensor or switch. A text name such as `At home` or `Night quiet` fails with an error that gives the entity ID to use. An ID that does not exist fails with an error that lists the valid IDs and, when one is close, asks "Did you mean ...?". A speaker group or an area written as text fails the same way, with the entity ID or area ID to use.

### How long it lives

| Field | Type | Default | Meaning |
|---|---|---|---|
| `id` | text | generated, for example `hu_3f9a1c02b7` | Set a fixed `id` to replace the earlier message with the same `id` and to clear it later. Without an `id`, every call creates a new message; its generated `id` is in the response. Lowercase letters, digits, `-` and `_`, up to 64 characters. |
| `timeout` | seconds or duration | setting Default timeout, shipped as 24 hours | The message ends on every channel after this time, also across restarts. `0` means no timeout. Maximum 365 days. |
| `tag` | text | none | A group name, with the same character rules as `id`. Card filters, policies and the clear actions use it to find messages. |
| `condition` | object | none | Show the message only while an entity matches or a template is true, optionally for a set time. See [Conditions](#conditions). |
| `mode` | `once`, `recurring` | `once` | `once`: the message is shown once. With a `condition` it waits until the condition is true and ends for good when it turns false; without one it stays until its `timeout`, a dismissal or a clear. `recurring`: needs a `condition`. The message is shown whenever the condition is true, hidden when it is false and shown again when it turns true. A call with `mode: recurring` and no `condition` is refused. |

Replacing a message with the same `id`:

- Every field takes the value of the new call. Fields you leave out get their defaults; they do not keep the old value.
- The timeout starts again.
- Users who closed the message see it again.

The setting Maximum number of stored messages (default 50) limits how many messages can exist. When it is reached, Heads Up removes the oldest message with the lowest severity: `passive` first, then `info`, then `warning`. It never removes a `critical` message. If none can be removed, the call fails with "Heads Up already holds 50 banners and none can be evicted."

### What people can do with it

| Field | Type | Default | Meaning |
|---|---|---|---|
| `dismiss` | `off`, `user`, `everyone` | dismissible, scope from the setting Default dismiss scope (shipped as `user`) | To whom a dismissal applies. `user`: only the person who dismisses it; closing hides the message for that person and takes back only their push. `everyone`: one dismissal ends the message for all. `off`: nobody can dismiss it, so dismiss buttons and `snooze` are rejected; it still ends by itself (condition false, timeout) or by an admin clear. A dismissal removes the message from all channels except speak and mail. Write `"off"` in quotes in YAML: an unquoted `off` is read as false (Heads Up accepts that too). |
| `snooze` | `off`, `user`, `everyone` | setting Messages can be snoozed by default, shipped as off; scope from the setting Default snooze scope | To whom a snooze applies. `user`: the banner, the push and the popup offer Snooze and a snooze hides the message only for the person who snoozes it. `everyone`: a snooze hides it for all. `off`: nobody can snooze it. The message returns after the chosen time. Rejected together with `dismiss: off`. |
| `snooze_options` | list of durations, 1 minute to 7 days, at most 6 | setting Snooze choices on the banner, shipped as 15 minutes, 1 hour, 4 hours | The choices the banner offers. The push and the popup have one Snooze time, the setting Snooze time on push and popup. The timeout and the condition keep running while a message is snoozed. Creating the message again with the same `id`, or a recurring condition turning false and true again, ends all snoozes. |
| `snooze_custom` | boolean | `false` | The card's snooze row also offers **Other…**: the viewer types a number of minutes or a time of day. Allowed from 1 minute to 24 hours and not past the end of the message. Needs a message that can be snoozed. |
| `actions` | list of up to 3 buttons | none | Your own buttons. See [Buttons and snooze](#buttons-and-snooze). |

### Mail text of this message

| Field | Type | Default | Meaning |
|---|---|---|---|
| `mail_subject` | text, at most 200 characters | the subject template on the Channels page | The subject of the mail for this message only. It takes the placeholders `{severity}`, `{title}`, `{message}`, `{person}`, `{person_id}`, `{id}` and `{tag}`. Each recipient gets their own mail, so `{person}` and `{person_id}` are that recipient. `{person}` is the friendly name of the person entity, for example `Philip Smith`; `{person_id}` is the part of the entity ID after `person.`, for example `philip`. Needs `mail` in `channels`. |
| `mail_body` | text, at most 2000 characters | the body template on the Channels page | The body of the mail for this message only, with the same placeholders. Needs `mail` in `channels`. |

For example, `mail_subject: "{person}"` with `mail_body: "{title}: {message}"` sends each person a mail whose subject is their name and whose body holds the title and the message. An unknown placeholder or an empty text is refused.

### Response

| Key | Value |
|---|---|
| `id` | The `id` of the message. |
| `status` | `created`, `updated` or `waiting` (stored, condition not true yet). |
| `channels` | For each channel the counts `sent`, `held`, `skipped` and `failed`. A message that waits for its condition counts as `held`. |
| `reasons` | A list with one entry for every delivery that is held or skipped: `channel`, `recipient` (the person, or the speaker or address), `result` and `reason`, for example `no_usable_device`. Empty when everything is sent. |

With `dry_run: true` the response has `status: dry_run` and the plan instead of the keys above: `rows` (one per channel and recipient, with `result` `sent`, `held`, `skipped` or `failed`, a `reason`, the `address` of a mail, the `push_level` of a push, `until` for a held delivery, and `via` for a delivery a policy adds), `policies` (the policies that apply), `later` (what escalations, reminders and summaries would follow), `held_for_summary` and `acknowledge`. The plan uses the real clock and the real presence, and the same checks as a send, so a call that is refused when sent is refused as a dry run.

```yaml
- action: heads_up.notify
  data:
    message: The garage door is open.
    severity: critical
    channels: [push]
    audience: binary_sensor.heads_up_audience_at_home
    dry_run: true
  response_variable: plan
```

A message without the `banner` channel is stored so that it can be updated and cleared, but the card does not show it. The counts and `reasons` come from the plan made before sending: `sent` means the notification was handed to the channel's service. A delivery that is held or skipped later (`rate_limited`, `duplicate`, quiet hours, the speech pause) or that fails is in the Message Log, not in the response. A call that replaces a message counts speech and mail as skipped (`already_spoken`, `already_sent`) for recipients that already got them.

### Buttons and snooze

A message can carry up to 3 buttons of its own. Each button has these keys:

| Key | Default | Meaning |
|---|---|---|
| `key` | required | Lowercase letters, digits, `_` and `-`. Names the button in the event. |
| `label` | required | The text on the button, 1 to 40 characters. |
| `dismiss` | `false` | `true`: pressing it also closes the message for the person who pressed it. Rejected with `dismissible: false`. |
| `destructive` | `false` | `true`: the button text is red on the banner and in the popup, and on an iPhone in the push. Android shows a push button the same either way. |
| `require_auth` | `false` | `true`: a push button works only when the phone is unlocked (iOS, and Android 12 and later). The banner and the popup are in an open, signed-in browser already and ignore it. |
| `action` | none | A Home Assistant action the card runs, like `tap_action`. The popup does not run it; it only fires the event. |

Pressing a button fires the event `heads_up_banner_action` with `id`, `tag`, `key`, `user_id`, `person` (the person entity linked to that user, or `null`) and `channel` (`banner`, `popup` or `push`, where it was pressed). After the message was dismissed, acknowledged or its condition turned false, a press is refused with `message_ended` and fires no event; the setting "Disable message buttons once the message has ended" turns this off. A press on a message that was removed is always refused (`not_found`).

A message that can be snoozed for 30 minutes or 2 hours, with one button that closes it for the person who pressed it and fires an event:

```yaml
action: heads_up.notify
data:
  id: laundry_done
  message: The washing machine has finished.
  severity: info
  channels: [banner]
  snooze: user
  snooze_options:
    - minutes: 30
    - hours: 2
  actions:
    - key: ack
      label: Got it
      dismiss: true
```

An automation can react to the button:

```yaml
triggers:
  - trigger: event
    event_type: heads_up_banner_action
    event_data:
      id: laundry_done
      key: ack
```

Snooze needs `dismissible: true`. The card runs a button's `action` itself, so a button that opens a dashboard works only where a card is open.

### Conditions

`condition` makes a message wait for, and follow, the state of your home. Use either `entity_id` (with `operator`, `state` and `attribute`) or `template`, not both. `for` works with both.

| Key | Default | Meaning |
|---|---|---|
| `entity_id` | required unless `template` is set | The entity to watch. It must exist when you call the action. |
| `template` | none | A Home Assistant template. The condition holds while it renders true (`true`, `on`, `yes`, `1`). It cannot be combined with `entity_id`, `operator`, `state` or `attribute`. |
| `for` | none | How long the condition must hold without a break before the message shows, for example `{minutes: 5}` or `"00:05:00"`. From 1 second to 7 days. See below. |
| `operator` | `equals` | How to compare. See the table below. |
| `state` | `"on"` for `equals` and `not_equals`; required for the others except `empty` and `not_empty`, which ignore it | The value or values to compare with. For `older_than`, the age. |
| `treat_unavailable_as` | none | `met` or `not_met`: what an `unavailable` or `unknown` entity counts as. Left out, it changes nothing. Not with `template`. |
| `attribute` | none | Compare this attribute instead of the state. The attribute value is compared as text. |

| `operator` | `state` | Matches when |
|---|---|---|
| `equals` | text or list | The value equals any of them. |
| `not_equals` | text or list | The value equals none of them. |
| `above` | one number | The value is greater than the number. |
| `below` | one number | The value is less than the number. |
| `between` | two numbers, low then high | The value is from low to high, both included. |
| `contains` | text or list | The value contains any of the texts. |
| `not_contains` | text or list | The value contains none of the texts. |
| `empty` | not used | The value is empty or only spaces. A missing attribute counts as empty. |
| `not_empty` | not used | The value has text other than spaces. A missing attribute does not match. |
| `older_than` | an age, such as `{hours: 24}` or `"24:00:00"`, from 1 minute to 365 days | The value is a timestamp at least that far in the past. |

`older_than` reads an ISO 8601 timestamp, such as `2026-03-05T08:00:00+00:00`. A value that is not one does not match, including a number of seconds. A timestamp without an offset is read in the Home Assistant time zone. The message shows when the timestamp gets old enough, also after a restart.

This reminds you of a sensor that has not reported for a day:

```yaml
action: heads_up.create_banner
data:
  id: door_silent
  message: The door sensor has not reported for a day.
  timeout: 0
  condition:
    entity_id: sensor.door_last_seen
    operator: older_than
    state:
      hours: 24
```

What happens:

- While the entity matches, the message shows.
- `mode: once`: the first time the entity stops matching, the message ends for good. The event `heads_up_banner_cleared` has `reason: condition`.
- `mode: recurring`: the message hides while the entity does not match and shows again when it matches. Users who closed it see it again.
- `unavailable` and `unknown` do not change anything, for every operator, unless you set `treat_unavailable_as`. `not_equals: "on"` does not match an unavailable entity. A message stays as it was until the entity has a real state again. This also applies while Home Assistant starts and entities are not loaded yet.
- `empty` and `not_empty` work on the state or the attribute. An empty list or object counts as empty.
- `above`, `below` and `between` do not change anything while the value is not a number. The other operators do not change anything while the attribute is missing.
- If the entity does not match when you call the action, the message waits and shows when the entity matches. To send a message only when the entity matches now, check it in the automation before the action.
- The `timeout` keeps running while a message waits.

#### `for`: hold for a while

- The message shows only after the condition has been true for the whole `for` time. If it turns false first, the wait starts again the next time it is true. While it waits the response status is `waiting`.
- Once shown, the message follows the condition as usual: `mode: once` ends it, `mode: recurring` hides it and waits `for` again the next time.
- After a Home Assistant restart or an integration reload, a message that was already shown stays. A message that was still waiting continues its wait. The time in between counts, although Heads Up cannot see what happened then.
- The first real value after the restart decides. If the condition is false, the wait ends. If it is true and the time is up, the message shows.
- If the entity is `unavailable` or `unknown` when the wait ends, nothing is shown; the wait starts again when it has a matching state.
- Keep `for` shorter than `timeout`, which keeps running during the wait. The shipped default timeout is 24 hours, so set `timeout` when `for` is that long or longer.

#### `template`: any condition you can write

- The template is checked when you call the action. A template that does not render yet (for example a missing entity) leaves the message waiting.
- Home Assistant re-evaluates it when an entity it reads changes, and for time functions such as `now()` on their own schedule.
- A template that fails to render later leaves the message as it was and logs a message at debug level.

```yaml
- action: heads_up.notify
  data:
    id: window_bedroom
    message: The bedroom window is open.
    severity: warning
    channels: [banner]
    condition:
      entity_id: binary_sensor.bedroom_window
      state: "on"
```

```yaml
- action: heads_up.notify
  data:
    id: vacuum_stuck
    message: The vacuum needs help.
    severity: warning
    channels: [banner]
    mode: recurring
    timeout: 0
    condition:
      entity_id: vacuum.downstairs
      state: [error, idle]
```

```yaml
- action: heads_up.notify
  data:
    id: living_room_hot
    message: The living room is warm.
    severity: warning
    channels: [banner]
    mode: recurring
    timeout: 0
    condition:
      entity_id: sensor.living_room_temperature
      operator: above
      state: 25
```

```yaml
- action: heads_up.notify
  data:
    id: note_set
    message: A note was left.
    severity: warning
    channels: [banner]
    mode: recurring
    timeout: 0
    condition:
      entity_id: input_text.door_note
      operator: not_empty
```

```yaml
- action: heads_up.notify
  data:
    id: garage_open
    message: The garage door has been open for 10 minutes.
    severity: warning
    channels: [banner, push]
    audience: binary_sensor.heads_up_audience_at_home
    mode: recurring
    timeout: 0
    condition:
      entity_id: cover.garage_door
      state: "open"
      for:
        minutes: 10
```

```yaml
- action: heads_up.notify
  data:
    id: evening_window
    message: A window is open in the evening.
    severity: warning
    channels: [banner]
    mode: recurring
    timeout: 0
    condition:
      template: "{{ is_state('binary_sensor.bedroom_window', 'on') and now().hour >= 20 }}"
```

## `heads_up.create_banner`

The shortcut for a message that only shows a banner. It equals `heads_up.notify` with `channels: [banner]`. Every field means the same as in `notify`; follow the links in the table. It has no `channels`, `recipients`, `audience`, `speakers`, `tts_message` or `policy` fields, and it adds `people`. Every policy that applies to the message is used.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `message` | text | required | As in [`notify`](#what-the-message-says). |
| `id` | text | generated | As in [`notify`](#how-long-it-lives). |
| `title` | text | none | As in `notify`. |
| `severity` | `passive`, `info`, `warning`, `critical` | `warning` | As in `notify`, but the default is `warning`. |
| `icon` | icon | the icon of the severity | As in `notify`. |
| `image` | text | none | As in `notify`. |
| `color` | text | none | As in `notify`. |
| `icon_url` | text | none | As in `notify`. |
| `subtitle` | text | none | As in `notify`. |
| `progress` | object | none | As in `notify`. |
| `tap_action` | object with `action` | none | As in `notify`. |
| `timeout` | seconds or duration | setting Default timeout | As in `notify`. |
| `tag` | text | none | As in `notify`. |
| `condition` | object | none | As in `notify`. See [Conditions](#conditions). |
| `mode` | `once`, `recurring` | `once` | As in `notify`. |
| `dismissible` | boolean | `true` | `false` is `dismiss: off` of `notify`. |
| `dismiss_scope` | `user`, `global` | setting Default dismiss scope | `user` and `global` are `dismiss: user` and `dismiss: everyone` of `notify`. |
| `snoozable` | boolean | setting Messages can be snoozed by default | `true` is `snooze: user` of `notify`; rejected with `dismissible: false`. |
| `snooze_scope` | `user`, `global` | setting Default snooze scope | `user` and `global` are `snooze: user` and `snooze: everyone` of `notify`. |
| `snooze_options` | list of durations | setting Snooze choices on the banner | As in `notify`. |
| `snooze_custom` | boolean | `false` | As in `notify`. |
| `actions` | list of up to 3 buttons | none | As in `notify`. See [Buttons and snooze](#buttons-and-snooze). |
| `audience` | audience sensor | everyone | Show the banner only to the members of the audience as of the call, like `audience` in `notify`. Give only one of `audience`, `recipients` and `people`. |
| `recipients` | list of person entities | everyone | Show the banner only to the users linked to these persons. |
| `people` | list of person entities | everyone | The same as `recipients`; kept for existing automations. See below. |

Response data:

| Key | Value |
|---|---|
| `id` | The `id` of the banner. |
| `status` | `created`, `updated` or `waiting`, as in `notify`. |
| `evicted` | Only present when a banner was removed to make room. The `id` of that banner. |

```yaml
- action: heads_up.create_banner
  data:
    id: front_door
    title: Front door open
    message: The front door has been open for 10 minutes.
    severity: warning
    timeout:
      minutes: 30
```

```yaml
- action: heads_up.create_banner
  data:
    message: Water detected under the dishwasher.
    severity: critical
    timeout: 0
    dismissible: false
    tap_action:
      action: navigate
      navigation_path: /lovelace/kitchen
  response_variable: banner
```

### People

`people` lists person entities, for example `person.alex`. A user sees the banner if one of the listed people is linked to that user. The link is the person's `user_id` attribute, visible in Developer tools > States. Users without a linked person only see banners without `people`.

Targeting decides who receives the banner in the card. It is not access control: administrators can see all banners with the card option `show_all`, and anyone with access to the Home Assistant files can read them. Do not put secrets in banners.

```yaml
- action: heads_up.create_banner
  data:
    message: Your parcel was delivered.
    severity: info
    people:
      - person.alex
```

## `heads_up.push`

Shortcut for `notify` with `channels: [push]` and no policies. It needs `audience` or `recipients`. With an `id` the message is tracked like a `notify` message and is removed by `heads_up.clear_notifications`. Without an `id` it is delivered once and no record is kept, so a later `clear_notifications` cannot take it back. The response holds `id`, `status` (`sent_once` without an `id`) and `channels`, as in `notify`. See [Push notifications](configuration.md#push).

| Field | Type | Default | Meaning |
|---|---|---|---|
| `message` | text | required | As in `notify`. |
| `id` | text | none | Set a fixed `id` to replace the earlier message with the same `id` and to clear it later. Without an `id`, the message is sent once and cannot be cleared. |
| `title` | text | none | As in `notify`. |
| `severity` | `passive`, `info`, `warning`, `critical` | `info` | As in `notify`. |
| `icon` | icon | the icon of the severity on the card and popup | The icon of the card and popup. On a push it is the status bar icon on Android. On iOS it is the sender icon of the notification, which also needs a title. |
| `timeout` | seconds or duration | setting Default timeout | Only used when `id` is set. |
| `actions` | list of up to 3 buttons | none | As in `notify`. |
| `tag` | text | none | As in `notify`. |
| `tap_action` | object with `action` | none | As in `notify`. |
| `image` | text | none | As in `notify`. |
| `color` | text | none | As in `notify`. |
| `icon_url` | text | none | As in `notify`. |
| `subtitle` | text | none | As in `notify`. |
| `tts_message` | text | the title if set, otherwise the message | The text for the speak channel. |
| `recipients` | list | one of `audience` or `recipients` | Persons, phones, speakers or groups, depending on the channel. |
| `audience` | audience sensor | one of `audience` or `recipients` | The entity ID of an audience sensor, for example `binary_sensor.heads_up_audience_at_home`. Not available for `speak`. |

```yaml
- action: heads_up.push
  data:
    message: The washing machine is done.
    recipients:
      - person.alex
```

## `heads_up.popup`

Shortcut for `notify` with `channels: [popup]` and no policies. It needs `audience` or `recipients`; the fields are those of `heads_up.push`. With an `id` the message is tracked like a `notify` message and is removed by `heads_up.clear_notifications`. Without an `id` it is delivered once and no record is kept, so a later `clear_notifications` cannot take it back. The response holds `id`, `status` (`sent_once` without an `id`) and `channels`, as in `notify`. See [Popups](configuration.md#popup).

| Field | Type | Default | Meaning |
|---|---|---|---|
| `message` | text | required | As in `notify`. |
| `id` | text | none | Set a fixed `id` to replace the earlier message with the same `id` and to clear it later. Without an `id`, the message is sent once and cannot be cleared. |
| `title` | text | none | As in `notify`. |
| `severity` | `passive`, `info`, `warning`, `critical` | `info` | As in `notify`. |
| `icon` | icon | the icon of the severity | Replaces the default icon in the popup. |
| `timeout` | seconds or duration | setting Default timeout | Only used when `id` is set. |
| `actions` | list of up to 3 buttons | none | As in `notify`. |
| `tag` | text | none | As in `notify`. |
| `tap_action` | object with `action` | none | As in `notify`. |
| `image` | text | none | As in `notify`. |
| `tts_message` | text | the title if set, otherwise the message | The text for the speak channel. |
| `recipients` | list | one of `audience` or `recipients` | Persons, phones, speakers or groups, depending on the channel. |
| `audience` | audience sensor | one of `audience` or `recipients` | The entity ID of an audience sensor, for example `binary_sensor.heads_up_audience_at_home`. Not available for `speak`. |

```yaml
- action: heads_up.popup
  data:
    message: Someone is at the door.
    audience: binary_sensor.heads_up_audience_at_home
```

## `heads_up.speak`

Shortcut for `notify` with `channels: [speak]` and no policies. It needs `recipients` (speakers or groups) and has no `audience` field, because speech goes to speakers, not to people. With an `id` the message is tracked like a `notify` message and is removed by `heads_up.clear_notifications`. Without an `id` it is delivered once and no record is kept, so a later `clear_notifications` cannot take it back. The response holds `id`, `status` (`sent_once` without an `id`) and `channels`, as in `notify`. See [Speech](configuration.md#speech).

| Field | Type | Default | Meaning |
|---|---|---|---|
| `message` | text | required | As in `notify`. |
| `id` | text | none | Set a fixed `id` to replace the earlier message with the same `id` and to clear it later. Without an `id`, the message is sent once and cannot be cleared. |
| `title` | text | none | As in `notify`. |
| `severity` | `passive`, `info`, `warning`, `critical` | `info` | As in `notify`. |
| `icon` | icon | none | Speech has no icon, so the field has no effect. |
| `timeout` | seconds or duration | setting Default timeout | Only used when `id` is set. |
| `actions` | list of up to 3 buttons | none | As in `notify`. |
| `tag` | text | none | As in `notify`. |
| `tap_action` | object with `action` | none | As in `notify`. |
| `tts_message` | text | the title if set, otherwise the message | The text for the speak channel. |
| `volume` | number from 0 to 1 | none | Sets this volume on a media player before it speaks. Without it the volume stays as it is. Assist satellites and players that cannot set their volume ignore it. The volume is not restored afterwards. |
| `recipients` | list | required | Speakers, Assist satellites, group sensors (`sensor.heads_up_group_...`) or area IDs. |

```yaml
- action: heads_up.speak
  data:
    message: Dinner is ready.
    recipients:
      - media_player.kitchen
```

## `heads_up.clear_notifications`

Removes messages from every channel: the banner, the push on the phones, the popup, the speech queue entry and the entry in the notification bell. You choose which messages with up to four filters. A message must match every filter you fill in. A message without the banner channel, such as a `notify` call with `channels: [push]` and an `id`, is removed too. Messages from watch rules are never removed; disable or delete the rule instead.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `id` | text | none | The `id` of the message to remove. |
| `tag` | text | none | Removes messages with this tag. |
| `severity` | list of `passive`, `info`, `warning`, `critical` | none | Removes messages with one of these severities. |
| `channels` | list of `banner`, `push`, `popup`, `speak`, `persistent`, `mail`, `inbox`, `custom_<id>` | none | Removes messages whose call named at least one of these channels. A channel a policy added is not counted. |
| `all` | boolean | `false` | `true` removes every message. It cannot be combined with another field. |

Fill in at least one field, or set `all: true`. A call without any is refused and removes nothing, so a template that comes out empty cannot clear everything.

Response data: `cleared`, the number of removed messages. An unknown `id` returns `cleared: 0`; it is not an error.

```yaml
- action: heads_up.clear_notifications
  data:
    id: garage_open
```

Remove every critical message that was sent as a push or a popup:

```yaml
- action: heads_up.clear_notifications
  data:
    severity: critical
    channels: [push, popup]
```

Remove everything:

```yaml
- action: heads_up.clear_notifications
  data:
    all: true
```

## `heads_up.clear_banner`

Deprecated: use `heads_up.clear_notifications`. The action keeps working and writes one warning to the log per Home Assistant start.

Removes banners by `id`, by `tag`, or both. With both, a banner must match both. It leaves messages without the banner channel alone.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `id` | text | one of `id` or `tag` | The `id` of the banner to remove. |
| `tag` | text | one of `id` or `tag` | Removes every banner with this tag. |

Response data: `cleared`, the number of removed banners. An unknown `id` returns `cleared: 0`; it is not an error.

```yaml
- action: heads_up.clear_banner
  data:
    tag: laundry
```

## `heads_up.clear_all`

Deprecated: use `heads_up.clear_notifications` with `all: true`. The action keeps working and writes one warning to the log per Home Assistant start.

Removes every stored message on every channel, including messages that cannot be closed and messages without a banner. No fields. Response data: `cleared`, the number of removed messages.

```yaml
- action: heads_up.clear_all
```

## `heads_up.get_trace`

Returns the delivery trace: one entry for every result of every channel and recipient, newest first. Use it to find out why a message did or did not arrive. The trace holds the History setting Trace entries (500 by default) and survives a restart. The action only returns a response, so call it with `response_variable`.

| Field | Type | Default | Meaning |
|---|---|---|---|
| `message_id` | text | none | Only the entries of the message with this `id`. |
| `limit` | number from 1 to 1000 | `100` | The most entries to return. |

Response data: `entries`, a list of `time`, `message_id`, `channel`, `recipient`, `result` and `reason`. An unknown `message_id` returns an empty list.

```yaml
- action: heads_up.get_trace
  data:
    message_id: window_bedroom
    limit: 20
  response_variable: trace
```

## Errors

| Message | Cause |
|---|---|
| Heads Up is not set up. Add the integration first. | The integration is not added or is disabled. |
| Heads Up already holds N banners and none can be evicted. | The limit is reached and every message is `critical`, or eviction is turned off. |
| Condition entity X does not exist. | `condition.entity_id` names an entity Home Assistant does not know. |
| Validation error on `template`, `for` or an entity field | The template does not parse, `for` is over 7 days, or `template` is combined with `entity_id`, `operator`, `state` or `attribute`. |
| Audience, recipient or policy "X" does not exist. | A name in `audience`, `recipients`, `speakers` or `policy` is unknown. The message lists the valid names. |
| A sentence naming the field, for example "The field message is required." | A field breaks the rules in the tables above. Nothing is stored. |

## Events

Each change fires an event. Use them as automation triggers.

| `event_type` | Data |
|---|---|
| `heads_up_banner_created` | `id`, `severity`, `tag` |
| `heads_up_banner_updated` | `id`, `severity`, `tag` |
| `heads_up_banner_dismissed` | `id`, `tag`, `scope` (`user` or `global`), `user_id` |
| `heads_up_banner_snoozed` | `id`, `tag`, `scope` (`user` or `global`), `user_id`, `until` |
| `heads_up_banner_unsnoozed` | `id`, `tag`, `user_id`, `reason` (`user` or `ended`) |
| `heads_up_banner_action` | `id`, `tag`, `key`, `user_id`, `person`, `channel` (`banner`, `popup` or `push`) |
| `heads_up_banner_expired` | `id`, `tag` |
| `heads_up_banner_cleared` | `id`, `tag`, `reason` (`action`, `clear_all`, `condition`, `evicted`, `admin`, `rule`) |
| `heads_up_delivery_failed` | `id`, `tag`, `channel`, `origin`, `reached`, `failed` |

The event names say "banner" for every message, whatever its channels.

`heads_up_banner_unsnoozed` fires when someone ends a snooze in the card (`reason: user`) and when the snooze time runs out (`reason: ended`). A snooze that ran out while Home Assistant was stopped fires once at the next start. For a global snooze that ran out, `user_id` is empty.

Banners from [watch rules](#watch-rules) fire `created` when the entity enters the state and `cleared` with `reason: rule` when it leaves, or when the rule is disabled or deleted. Their `id` starts with `rule_` and their `tag` is `rule`.

`heads_up_delivery_failed` fires once per channel and delivery step when a send failed or the message reached nobody on that channel. `origin` is `message` (the call itself), `escalation`, `reminder`, `fallback` or `deliver`. `reached` counts the recipients that got it. `failed` lists `{recipient, reason}` and, when the recipient is a person's device, `person`. The reasons are `send_failed`, `service_not_found`, `device_missing`, `entity_missing`, `no_tts_engine`, `no_announce_entity`, `no_recipients`, `no_usable_device`, `channel_not_accepted`, `group_empty`, `unknown_audience`, `unknown_recipient`, `person_not_found`, `no_user`, `presence_unknown` and `rate_limited`. Quiet hours, holds, duplicates, the speech cooldown and a recipient who is switched off (`recipient_disabled`) are choices, not failures, and fire nothing. An audience that leaves a [shared screen](configuration.md#shared-screens) out of a channel fires nothing for it. A dry run in the panel fires nothing, and neither does the first delivery after a restart. The banner channel never fires it.

```yaml
triggers:
  - trigger: event
    event_type: heads_up_delivery_failed
    event_data:
      channel: push
conditions:
  - condition: template
    value_template: "{{ trigger.event.data.reached == 0 }}"
```

A banner whose timeout passed while Home Assistant was stopped is removed at the next start and fires `heads_up_banner_expired` then.

```yaml
triggers:
  - trigger: event
    event_type: heads_up_banner_dismissed
    event_data:
      id: front_door
```

## Watch rules

A watch rule shows a banner while an entity is in a state or a template is true. It always works like `mode: recurring`: when the condition no longer holds, the banner is hidden, and it is shown again the next time the condition holds. You set it up once in the panel's Watch rules page or in the integration. Rules are stored in Heads Up, not in a dashboard, so several cards with different filters share the same rules and messages without copying them, and every Heads Up card shows the banner.

An automation does the same: a trigger that calls `heads_up.create_banner`, or `heads_up.notify` with `channels: [banner]`, with `condition` filled in. See [Conditions](#conditions).

### Add a rule

1. Go to Settings > Devices & services > Heads Up.
2. Choose "Add watch rule".
3. Fill in the form and submit.

The panel's Banner watch rules page has the same form with a switch at the top right between the Visual editor and the YAML editor. The YAML editor shows the rule with the keys of the form (`name`, `entity_id`, `state`, `message`, `color`, `actions` and so on, with `for` in seconds); Save checks it like the form does. Switching back to the Visual editor reads the YAML into the form. An unquoted `on` or `off` as a state is read as the word.

| Field | Default | Meaning |
|---|---|---|
| Rule name | – | Shown in the list of rules only. |
| Entity | – | The entity to watch. It must exist when you save. Use this or Template. |
| Condition | Equals | How to compare: equals, does not equal, above, below, between, contains text, does not contain text, is empty, is not empty, is older than. |
| State | empty; `on` is used for equals and does not equal | The values to compare with. Above and below take one number, between takes two (low, high). Is empty and is not empty need no value; one you enter is not saved. |
| Age | – | For is older than, instead of State: how old the timestamp must be, from 1 minute to 365 days. |
| Show | One banner for each entity | Only for several entities. One banner for each entity, or one summary for all of them. |
| Attribute | none | Compare this attribute instead of the state. The value is compared as text; numeric conditions need a number. |
| Template | none | Use instead of Entity: a Home Assistant template that is true while the banner should show. Leave Condition, State and Attribute empty. `{name}` in the message is then the rule name. |
| When the entity is unavailable | hide the banner | Condition is met: `unavailable` or `unknown` counts as a match, next to the normal comparison. Not used with a template. |
| Condition must hold for | none | Optional, up to 7 days. The banner appears only after the condition has held this long without a break. A restart does not start the wait again. |
| Message | – | Banner text, up to 1000 characters. `{name}` becomes the entity's name. Home Assistant templates such as `{{ states('input_text.reason') }}` are rendered; the text updates when the entities the template reads change (not for `now()`). |
| Title | none | Up to 100 characters. |
| Severity | `warning` | Color, icon and sort order, as for [the action fields](#heads_upnotify). |
| Icon | severity icon | Replaces the default icon. |
| Audience | none | Show only to the members of this audience at the moment the banner appears. A person who joins the audience while the banner shows does not see it; an audience with nobody in it gives a banner nobody sees. Use Audience or People, not both. |
| People | everyone | Show only to users linked to these person entities. |
| Dismissible | off | Off: no close button. On: each user can hide the banner. |
| Dismiss scope | per user | Per user: closing hides it for that user until the condition turns false and true again. Everyone: it hides for all until then. |
| Buttons | none | Up to 3 buttons. Each has a text, a key, switches for closing the message, red text and an unlocked phone, and an action to run. Pressing one fires the event `heads_up_banner_action`, with `id` starting with `rule_`. See [Buttons and snooze](#buttons-and-snooze) for the keys. |
| Tap action | none | What happens when the banner or the push is tapped: open a page of Home Assistant, open a web address, show an entity or run an action (with an entity and JSON data). The same action as `tap_action` in [the action fields](#heads_upnotify). An action of another type, set in the full form on the integration page, stays as it is. |
| Image | none | A picture under the message, same format as `image` in [the action fields](#heads_upnotify). |
| Subtitle | none | Same as `subtitle` in [the action fields](#heads_upnotify). |
| Color | none | Same as `color` in [the action fields](#heads_upnotify). |
| Sender icon | none | Same as `icon_url` in [the action fields](#heads_upnotify). |
| Progress bar from an entity | none | Same as `progress` in [the action fields](#heads_upnotify): the entity, chosen from the entities whose state is a number now, then the value where the bar is empty (default 0) and full (default 100), and the seconds between two updates (1 to 300). A rule has no `value` and no `auto_update`. |
| Enabled | on | Off hides the banner without deleting the rule. |

To change or delete a rule, open it from the same page. Changes apply at once; no restart is needed.

### Watch several entities

One rule can watch many entities, such as all your battery sensors. Each entity that matches the condition gets its own banner.

In the Watch rules page, choose "Several entities are in a state". In the integration's form, leave Entity empty and fill at least one filter.

| Filter | Picks |
|---|---|
| Entity ID pattern | Entity IDs that fit. `*` stands for any text, as in `sensor.*_battery`. |
| Labels | Entities with one of these labels, on the entity or its device. |
| Areas | Entities in one of these areas, their own or their device's. |
| Device classes | Entities of one of these device classes, such as `battery`. |
| Exclude entities | Entities the filters must not pick. |

An entity must pass every filter you fill. Disabled entities and the entities of Heads Up are never picked. Entities that appear later or get a label are picked up without saving the rule again.

The page counts what the filters pick before you save. Condition, State, Attribute, hold time and the other fields apply to each entity on its own. In the message, `{name}`, `{state}` and `{area}` are the entity's, and templates get `entity_id`.

- A rule shows at most 50 banners. The others are listed under Needs attention and show when a place is free.
- Saving the rule notifies the matches as your policies say. At most 5 pushes per device go out in a minute by default. Further ones are not sent later.
- A closed banner stays closed over a restart, until its entity stops matching.

The actions have no filters. Use one call per entity in an automation.

#### One summary for all

Set Show to "One summary for all" when a banner for each entity is too much. The rule then shows one banner while at least one entity matches the condition. Pick this for large sets: a push per entity can hit the push limit above, one summary does not.

- In the message, `{count}` is the number of entities that match. `{names}` lists the first 10 by name, then "and N more". `{name}` is the rule name; `{state}` and `{area}` are empty.
- An entity that starts to match and was not counted yet shows the summary again, also to people who closed it. A snooze ends, an acknowledgement is cleared, the push goes out again and the policies start over.
- An entity that stops matching only changes the text. A closed summary stays closed.
- A summary that was closed stays closed over a restart, until nothing matches or a new entity joins.
- The summary has no limit of 50. Hold time, condition and unavailable apply to each entity before it counts.

The panel's Banner watch rules page lists the rules in a table: the rule, what it watches, and what it shows with a badge for its state (showing now, not showing, off). Open a row for the details, Edit and Switch off. The form opens in a window and has four sections: When (an entity in a state, or a template, and an optional hold time), What to show (message, title, severity, icon, image), Who sees it (everyone, an audience or chosen people) and Behaviour (dismissible, dismiss scope, snooze, the policy). Closing the window with unsaved changes asks first. A sentence under the form says in words what the rule does. The page does not edit the buttons and the tap action; change them in the form under Settings > Devices & services > Heads Up.

<img src="images/watch-rule.png" width="500" alt="The New watch rule form on the Watch rules page: name, When an entity is in a state, entity, condition equals, value on, attribute and hold time">

### Examples

Each row is one rule. `{name}` in the message becomes the entity's name. The condition columns are what you enter in "Condition" and "State".

| Goal | Entity | Attribute | Condition | State | Message | Severity |
|---|---|---|---|---|---|---|
| Window open | `binary_sensor.bedroom_window` | none | Equals | `on` | `{name} is open.` | warning |
| Door not locked | `lock.front_door` | none | Does not equal | `locked` | `{name} is not locked.` | critical |
| Dishwasher not idle or off | `sensor.dishwasher_status` | none | Does not equal | `idle`, `off` | `{name} is running.` | info |
| Room too warm | `sensor.living_room_temperature` | none | Above | `25` | `The living room is warmer than 25 °C.` | info |
| Room too cold | `sensor.living_room_temperature` | none | Below | `16` | `The living room is colder than 16 °C.` | warning |
| Battery low | `sensor.phone_battery` | none | Between | `5`, `15` | `The phone battery is low.` | warning |
| Printer reports a problem | `sensor.printer_status` | none | Contains text | `error`, `jam` | `The printer reports a problem.` | warning |
| Note left on the door | `input_text.door_note` | none | Is not empty | – | `Note: {{ states('input_text.door_note') }}` | info |
| Garage door not closed | `cover.garage_door` | `current_position` | Above | `0` | `{name} is open.` | warning |
| Door open too long | `binary_sensor.front_door` | none | Equals | `on` | `{name} has been open for 5 minutes.` | warning |

Notes:

- "Does not equal" with several values matches when the value equals none of them.
- "Above" and "below" take one number and exclude it. "Between" takes two numbers, low then high, and includes both.
- "Contains text" matches when any of the values is part of the state. "Does not contain text" matches when none is.
- "Is empty" matches an empty state or attribute, or one with only spaces. A missing attribute counts as empty, so "is not empty" does not match it.
- The value is compared as text for equals, does not equal and contains. The numeric conditions need a number in the state or attribute.

### What you see

- The banner shows while the condition is true and goes away when it is false. It has no timeout.
- With "Condition must hold for" set, a true condition first waits. The banner shows after that time, and the "time ago" text counts from then. If the condition turns false first, the wait starts again. Disabling, changing or deleting the rule also starts it again or ends it. A Home Assistant restart does not: the wait continues, and the time in between counts. For the example "Door open too long" set 5 minutes.
- While the entity is `unavailable` or `unknown`, or does not exist, the banner is hidden. This includes "does not equal": a rule "is not `on`" does not show for an unavailable entity.
- A numeric condition hides the banner while the value is not a number. A missing attribute hides it for every condition except equals, where it does not match.
- A dismissible rule hides the banner for the user who closed it, until the entity leaves the state and enters it again. A restart also brings it back.
- Rule banners do not count against the banner limit and are never evicted. `sensor.heads_up_active_banners` counts them.
- `heads_up.clear_banner` and `heads_up.clear_all` do not remove them, and administrators cannot clear them in the card. Disable or delete the rule instead.
- Events: see [actions](#events).
- "Policy" is empty (every automatic policy that applies to a rule message), `none` (no policy) or the name of one policy, which may be a manual policy. A named policy is the only one used for the rule.
- "Snoozable" needs "Dismissible". It adds a snooze button to the banner. "Snooze scope" and "Snooze choices" are optional; when empty, the integration options apply (per user; 15 minutes, 1 hour, 4 hours). "Viewer may choose the duration" adds **Other…** to the choices, as `snooze_custom` does. A snooze ends when the time passes or when the entity leaves the state, and a restart ends it too. Buttons are set in the Buttons field.

## The card

The card `custom:heads-up-card` shows the messages that have the `banner` channel, made with `heads_up.notify` or `heads_up.create_banner`. It is registered when the integration loads. You do not add a dashboard resource.

Add it in the dashboard YAML editor:

```yaml
type: custom:heads-up-card
```

The card shows a banner while it is active, not dismissed by you, and not removed by timeout, condition or `clear_banner`. Changes appear in an open dashboard without a reload. The card has a visual editor with every option below.

### Options

| Option | Type | Default | Meaning |
|---|---|---|---|
| `severity` | list of `critical`, `warning`, `info`, `passive` | all | Show only these severities. A single string is accepted. |
| `tag` | list of strings | all | Show only banners with one of these tags. A single string is accepted. |
| `max_items` | integer, 1 or more | no limit | Show at most this many banners, after sorting. Banners beyond the limit are never shown. |
| `collapsed_items` | integer, 1 or more | off | Show this many banners and a "Show N more" button for the rest. The button then reads "Show less". |
| `sort` | `severity` or `time` | `severity` | `severity`: critical first, then warning, info, passive; newest first within a severity. `time`: newest first. |
| `layout` | `comfortable` or `compact` | `comfortable` | `compact` puts each banner on one line. |
| `title` | text | none | A header above the banners. |
| `show_time` | boolean | `false` | Show how long ago the banner was created or replaced ("just now", "50 min ago", "3 h ago", "1 day ago", "2 days ago"). |
| `show_severity` | boolean | `false` | Show the text label ("Warning"). Without it, the icon and color show the severity. |
| `colorize` | `all`, `background`, `icon`, `bar` | `all` | Which parts take the severity color: background, icon and left bar; background only; icon and label only; left bar only. |
| `colors` | map of severity to color | the colors of the Severities page, else the theme | CSS color or theme variable per severity, for example `critical: "#c62828"`. YAML only: the card editor no longer shows it, because the panel's Severities page sets the colors for every card. A card with `colors` keeps them. |
| `clear_all` | boolean | `false` | Show a "Clear all" button in the header. |
| `show_inbox_button` | boolean | `false` | Show a small Open inbox button in the header. It opens your own inbox in a window. The button is part of the header, so it shows only while the card shows; with no banners and no empty message the card is hidden. |
| `swipe_to_dismiss` | boolean | `false` | Swipe a banner sideways to dismiss it. |
| `show_snoozed` | boolean | `true` | List your snoozed banners under the card with a Show now button. `false` hides the list. |
| `show_acknowledged` | boolean | `true` | Show the line "Acknowledged by Anna" under a banner that someone acknowledged. `false` hides the line; the Acknowledge button stays. |
| `show_all` | boolean | `false` | Administrators only: also show banners that are targeted at other people. Ignored for other users. |
| `show_empty` | boolean | `false` | Show an empty card when there are no banners. |
| `empty_message` | text | none | Show this text with an icon when there are no banners. Setting it shows the card, also without `show_empty`. |
| `empty_icon` | icon | `mdi:bell-check-outline` | Icon next to `empty_message`. |

An invalid value makes Home Assistant show a configuration error for the card with the reason.

Example:

```yaml
type: custom:heads-up-card
title: Notices
layout: compact
show_time: true
collapsed_items: 3
clear_all: true
swipe_to_dismiss: true
empty_message: All clear
```

### Looks

![Card with four banners: critical, warning, info and passive, each with a severity label and the time since it was created](images/card-default.png)

The card above uses `show_time: true` and `show_severity: true`. The variants below change one thing each.

#### Without severity label and time

This is the default. The icon and color show the severity.

```yaml
type: custom:heads-up-card
title: House Information
```

![Card without severity labels and times](images/card-no-label-no-time.png)

#### Custom colors

`colors` sets a color per severity. `colorize: background` colors only the banner background.

```yaml
type: custom:heads-up-card
title: House Information (custom colors)
colorize: background
colors:
  critical: "#8e24aa"
  warning: "#00897b"
  info: "#3949ab"
  passive: "#7cb342"
```

![Card with custom background colors](images/card-custom-colors.png)

#### Only the icon colored

`colorize: icon` leaves the background neutral. `max_items: 3` hides the fourth banner.

```yaml
type: custom:heads-up-card
colorize: icon
show_severity: true
max_items: 3
```

![Card with colored icons and labels on a neutral background](images/card-icon-color.png)

#### Collapsed list

`collapsed_items: 2` shows two banners and a "Show 2 more" button. `clear_all` adds a "Clear all" button that dismisses the banners for you only.

```yaml
type: custom:heads-up-card
title: House Information (max 2 shown)
show_time: true
collapsed_items: 2
clear_all: true
```

![Card showing two of four banners with Show 2 more and Clear all](images/card-show-more.png)

#### Compact

`layout: compact` puts each banner on one line and cuts long text with "…".

```yaml
type: custom:heads-up-card
title: House Information (Compact)
layout: compact
show_time: true
show_severity: true
```

![Card in compact layout](images/card-compact.png)

#### Empty

With `empty_message` the card stays visible when there are no banners. Without it, the card hides itself.

```yaml
type: custom:heads-up-card
title: Status
empty_message: All clear — no notifications
```

![Card with no banners and the text "All clear — no notifications"](images/card-empty.png)

#### Buttons and snooze

![A warning banner with a snooze button, a close button and three text buttons](images/card-buttons-snooze.png)

A banner with `snoozable: true` and up to 3 `actions` shows a snooze button and text buttons. See [Snooze and buttons](#snooze-and-buttons) and [Buttons and snooze](#buttons-and-snooze).

### What a banner shows

- An icon, the title (if set) and the message. The severity is shown by the icon and its color; `show_severity: true` adds the text label. When the label is hidden, screen readers still get it.
- With `show_time`, the time since the banner was created or replaced. It updates every 30 seconds.
- A dismiss button (48×48 px) when the banner is dismissible. What it does depends on `dismiss_scope` (see [Actions](#what-people-can-do-with-it)).
- For administrators, a "Clear for everyone" button on banners that are not dismissible. Banners from [watch rules](#watch-rules) have none; disable or delete the rule.
- When some banners in a card have a button and others do not, the others keep an empty space of the same width, so the text and times line up.

Critical banners sit in an `aria-live="assertive"` region, the others in a `polite` one. A screen reader hears each button with the banner it belongs to, for example "Dismiss: Garage door open" (the title, or the message cut to 60 characters).

In the compact layout, a long title or message is cut with "…" and the full text appears as a tooltip. A banner with a `tap_action` keeps its tap action; there is no tap to expand.

### Colors

Set the colors for every card on the panel's Severities page ([Configuration](configuration.md#severities)). In YAML, `colors` takes any CSS color (`#c62828`, `teal`, `rgb(…)`) or a theme variable (`var(--primary-color)`) for each of `critical`, `warning`, `info` and `passive`. Severities you leave out use the theme colors `--error-color`, `--warning-color`, `--info-color` and `--success-color`. A value the browser does not accept as a color falls back to the theme color. The card does not check contrast: choose colors that stay readable in your light and dark themes.

With `colorize: background` the icon and label use the theme text colors; with `colorize: icon` the background is the theme's secondary background and the left bar is not drawn.

### Clear all

The button dismisses every dismissible banner that the card shows, including banners behind "Show more", for you only. It does not remove banners for other users, except banners with `dismiss_scope: global`, which a dismissal removes for everyone, as the X button does. Banners with `dismissible: false` stay. The button appears only while at least one banner can be dismissed.

A dismissal belongs to the user, not to the card: a banner you dismiss disappears from every Heads Up card you see.

### Swipe to dismiss

Drag a dismissible banner sideways, left or right, by at least 80 px or 30% of its width. The banner slides out and is dismissed. A shorter drag snaps back. A swipe does not run the tap action. The X button stays. On a snoozable banner, a right swipe opens the snooze choices instead; see [Snooze and buttons](#snooze-and-buttons).

On touch screens the card tells the browser to keep vertical scrolling for itself (`touch-action: pan-y`).

### Snooze and buttons

A banner created with `snoozable: true` shows a snooze button (an alarm icon) next to the X. Pressing it opens a row of choices under the banner, for example "15 min", "1 h", "4 h". Pick one and the banner disappears for that time and then comes back. Escape closes the row. If the message was created with `snooze_custom: true`, the row ends with **Other…**: type a number of minutes or pick a time of day, then press **Snooze**. A time that has passed today means tomorrow. Anything under 1 minute or over 24 hours shows an error, and the backend also refuses a time after the end of the message. With `snooze_scope: user` (the default) it disappears only for you; with `global` for everyone. A banner that is not dismissible is never snoozable.

With `swipe_to_dismiss: true`, swiping a snoozable banner to the right opens the same row of choices; swiping left dismisses it. On other banners both directions dismiss.

By default (`show_snoozed: true`), a "Snoozed (2)" button appears under the card whenever you have snoozed banners; nothing appears while none is snoozed. Set `show_snoozed: false` to hide it. It opens a list with the time left ("back in 12 min") and a **Show now** button per banner that ends the snooze at once. A snooze with `snooze_scope: global` ends for everyone. The card shows even when all its banners are snoozed. It follows the `severity` and `tag` filters.

A banner with `actions` shows up to 3 text buttons under its message. A button fires the event `heads_up_banner_action`, can close the banner for you (`dismiss: true`) and can run a Home Assistant action, the same way a `tap_action` does. The compact layout shows no buttons. See [the action fields](#heads_upnotify) for the fields.

### Acknowledge

When an escalation or reminder policy applies to a banner ([Policies](configuration.md#policies)) and nobody has acknowledged it, the banner has an **Acknowledge** button next to its own buttons. Pressing it stops the escalations and reminders of that message for everyone. The banner stays on the dashboard and the button goes away. The compact layout shows no buttons, so it has no Acknowledge button; it still shows the line.

A banner that someone acknowledged shows a line under its text: "Acknowledged by Anna", "Acknowledged by Anna and 1 other" or "Acknowledged by Anna and 2 others". The name is the first word of the person's name; the first person is the one who acknowledged first. Someone without a person entity is counted but not named, and a banner acknowledged only by such a person shows "Acknowledged". The option `show_acknowledged: false` hides the line. Watch rule banners work the same, if a policy applies to the tag `rule`. The acknowledgement ends when the banner's condition turns false (rules) or when its severity changes.

### Empty card

With no banner to show, the card does one of three things:

- With `empty_message`: it shows the icon and the text, centered. With `title`, the header stays.
- With `show_empty: true` and no message: it shows an empty card.
- Otherwise it hides itself. On Home Assistant 2026.9.4 in a sections view, the cards above and below then sit at the usual distance and no gap remains.

### Image

A banner with an `image` shows the picture under its message, up to 180 px high. Paths under `/api/` and `/media/` are signed for you; `/local/` paths and external URLs are used as written. A picture that does not load is left out. The compact layout shows no picture. See [the action fields](#heads_upnotify) for the field.

### Tap action

A banner with a `tap_action` is a button. Tapping it passes the action to Home Assistant, which runs it. Tested: `navigate` and `perform-action`, both with `confirmation`. Add a `confirmation` to the tap action to show a dialog first. Any user who can see the banner can run its tap action; see [SECURITY.md](../SECURITY.md).

### Connection loss and restarts

When Home Assistant restarts, the card reconnects by itself. It shows "Heads Up is not available" until the integration has loaded, retries after 1, 2, 5 and 10 seconds and then every 30 seconds, and shows the banners again without a page reload.

### Not supported

- Banner text is shown as written; it is not translated. The card's own labels follow the language of your Home Assistant user: English, German, French or Spanish; other languages show English.
- There is no per-card setting for the dismiss behaviour: it comes from the banner.
