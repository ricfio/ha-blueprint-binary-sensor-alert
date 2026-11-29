# Binary Sensor Alert

Home Assistant automation blueprint that alerts one or more notification
targets when a `binary_sensor` or `input_boolean` remains in a selected issue
state for a configurable duration.

## Requirements

- Home Assistant `2024.10.0` or newer.
- The Home Assistant Companion app and the `mobile_app` integration for mobile
  notifications.

## Installation

1. Open **Settings → Automations & scenes → Blueprints**.
2. Import `blueprints/automation/binary-sensor-alert.yaml` from this repository.
3. Create an automation from **Binary Sensor Alert**.

## Features

- Delayed alert after one or more selected entities persist in the issue state
  for the configured duration.
- Separate notifications per entity or one aggregated notification for the
  selected group.
- Optional repeated notifications until the issue clears.
- A configurable maximum duration for each alert episode, preventing endless
  repeat cycles when recovery is not detected.
- Home Assistant persistent notifications.
- Mobile notifications for one or more Companion app devices.
- Other `notify` targets selected through the Home Assistant target selector.
- Optional clearing of Home Assistant and mobile notifications after recovery.
- Optional persistent recovery notifications with separate titles and messages,
  allowing the alert and its resolution to remain traceable.
- Additional conditions and custom actions for issue and recovery events.
- Android notification options and iOS interruption levels.

## Behavior

The automation triggers after the selected entity has continuously remained in
the configured issue state (`on` or `off`). The additional alert condition is
checked immediately before notifications are sent. Group notifications can be
configured as separate per-entity notifications or as one aggregated group
notification. In aggregated mode, recovery cleanup waits until all selected
entities have left the issue state. If repetition is enabled, the complete
notification sequence runs again after the configured interval, but never
beyond the configured maximum alert episode duration. A zero maximum duration
sends the initial notification only. A zero or empty repeat interval also
sends the initial notification only, preventing a tight notification loop.

When the entity leaves the issue state, the configured recovery delay is
applied. If clearing is enabled, the persistent Home Assistant notification
and mobile notifications are then removed. Other notify targets cannot be
cleared automatically because they do not share a common notification-tag
interface. Transitions to `unknown` or `unavailable` are ignored by the
recovery cleanup, so temporary entity availability problems do not dismiss an
active alert. A recovery notification can be enabled independently; it uses a
different identifier, so clearing the original alert does not remove the
recovery record. Recovery notifications sent to the Home Assistant panel stay
there until manually dismissed.

The automation runs in `restart` mode. A new trigger interrupts an active
repeat cycle, which prevents an old alert loop from continuing after a new
state transition.

## Inputs

The blueprint supports a custom friendly name, group notification mode,
templated title and message, click URL, notification targets, repeat timing,
maximum alert episode duration, platform-specific mobile options, and custom
actions. The notification title and message can use these
variables:

- `friendly_name`: the custom name or the entity/group name.
- `initially_triggered_at`: timestamp of the state transition that started the
  alert timer, before the configured delay.
- `trigger_state`: the state associated with the current trigger.
- `trigger_area`: the entity area, or `unknown area` when no area is assigned.
- `trigger_last_changed`: the last-changed timestamp of the triggering entity.

The default alert and recovery messages include the triggering state, area, and
last-changed time. Custom messages can use these variables as well.

For aggregated entity groups, the friendly name is built from entities
currently in the issue state. Separate notifications use the triggering
entity's friendly name. The default mobile click URL is `/lovelace/ROOM`;
replace it with a valid dashboard or deep link for your installation.

## Troubleshooting

- Check the entity state in **Developer tools → States** and confirm it matches
  the configured issue state.
- Confirm that the selected mobile devices expose the expected Companion app
  notify services. The blueprint derives each service as
  `notify.mobile_app_<device_name>` from the device name registered in the
  Companion App integration. If a device was renamed, reload the device list
  and select it again; also check **Developer tools → Actions** for the exact
  service name.
- If an alert is not sent, test the additional condition independently in the
  automation editor.

## Version

Current version: `0.1.0`.

## License

MIT License. See [LICENSE](LICENSE).
