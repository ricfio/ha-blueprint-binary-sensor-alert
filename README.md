# Binary Sensor Alert

Home Assistant blueprint that alerts selected targets when a `binary_sensor` or
`input_boolean` remains in a configured issue state.

## Requirements

- Home Assistant `2024.10.0` or newer.
- The Home Assistant Companion app and the `mobile_app` integration for mobile
  notifications.

## Installation

1. Open **Settings → Automations & scenes → Blueprints**.
2. Import `blueprints/automation/binary-sensor-alert.yaml` from this repository.
3. Create an automation from **Binary Sensor Alert**.

## Behavior and options

The alert is sent after the selected entity remains in `on` or `off` for the
configured alert delay. Alert notifications can be enabled or disabled, and
groups can notify separately per entity or use one shared notification.
Enable **Aggregate Entities** to use one shared notification for all selected
entities; leave it disabled to notify each entity separately.
Alert and recovery notifications can be enabled independently for the Home
Assistant notification panel, mobile devices, and additional notification
targets.
Optional global alert and recovery notification guards can be used to prevent
all notification channels from sending unless shared conditions are true at
the moment of delivery. Channel-specific notification conditions are evaluated
in addition to these global guards.
Mobile devices and additional notification targets can also be selected
separately for alerts and recoveries. Leave the event-specific selection empty
to reuse the corresponding shared list, preserving existing automation
configurations.
Each notification channel has its own optional **Notification Conditions**,
which are applied independently to alert and recovery notifications. All
configured conditions must be true for that channel's notification to be sent;
an empty list always allows it. A false, `unknown`, or `unavailable` condition
skips the notification.
Trigger Conditions use the same positive logic and are evaluated immediately
after any trigger. They gate the entire automation, including alert, recovery,
cleanup, and custom actions. If a condition is not explicitly true, the
automation stops.

For example, to suppress notifications while Do Not Disturb is active, add a
state condition requiring the binary sensor to be explicitly `off`:

```yaml
condition: state
entity_id: binary_sensor.do_not_disturb
state: "off"
```

Use the same pattern in **Trigger Conditions** for a Maintenance Mode sensor:
the automation runs only when `binary_sensor.maintenance_mode` is explicitly
`off`. If either sensor is `on`, `unknown`, or `unavailable`, the corresponding
condition fails. This fail-closed behavior avoids sending or executing actions
when the required state cannot be determined.
Each issue-state entry starts an in-memory episode. The alert delay is handled
inside that episode; recovery is observed only after the alert has actually
been sent. If recovery completes before the alert delay, the episode ends with
no alert, cleanup, or recovery notification. Recovery cleanup waits until all
selected entities recover and uses the configured recovery delay.

Repeats use the configured interval and stop at `alert_episode_timeout`. A zero
maximum duration or repeat interval sends only the initial alert. Recovery
cleanup ignores `unknown` and `unavailable` states. Recovery notifications are
optional and use a separate identifier from the original alert; Home Assistant
panel recovery notifications remain until manually dismissed.
Once recovery is detected, the repeat loop is stopped explicitly and cannot
send further alert repeats for that episode.

The automation uses `single` mode with an explicit concurrency limit, so a new
valid trigger does not interrupt an active episode. Episode state is not
persisted: a Home Assistant restart or automation reload can interrupt the
flow and does not recreate an alert or recovery action.

## Inputs

Key options include entity aggregation, alert and recovery messages, separate
alert and recovery URLs, event-specific notification targets and conditions, repeat timing,
maximum episode duration, platform options, and custom actions.

### Template variables

Alert and recovery title/message templates can use:

- `friendly_name`: the custom name or the entity/group name.
- `issue_started_at`: timestamp of the transition into the issue state, before
  the configured alert delay. Available in alert notification messages.
- `recovery_started_at`: timestamp of the transition out of the issue state,
  before the configured recovery delay. Available in recovery notification
  messages.
- `issue_time`: issue transition time formatted as `HH:MM`.
- `recovery_time`: recovery transition time formatted as `HH:MM`.
- `duration`: elapsed time in the issue state (live duration during alerts, final duration upon recovery).
- `alert_trigger_state`: the state associated with the alert trigger.
- `alert_trigger_area`: the entity area, or `unknown area` when no area is assigned.
- `alert_triggered_at`: the timestamp when the alert episode was triggered.
  It is retained for custom-template compatibility; use `issue_started_at` or
  `recovery_started_at` when the notification type matters.

The blueprint supplies fallback values for names, areas, and timestamps in its
built-in templates. Custom templates can use the variables listed above;
Home Assistant logs can help diagnose warnings about unavailable variables.
For notification syntax and mobile-specific options, see the [Home Assistant
Companion App notification documentation](https://companion.home-assistant.io/docs/notifications/notifications-basic/).

Default messages include the triggering state, area, and the relevant issue or
recovery transition time.

In recovery notifications, `issue_time` and `issue_started_at` refer to when the
entity entered the issue state, while `recovery_time` and `recovery_started_at`
refer to when it left that state.

Aggregated names list entities currently in the issue state; separate alerts
use the triggering entity's name. In aggregated mode, `issue_started_at`,
`recovery_started_at`, and `alert_triggered_at` refer to the entity that
caused the trigger, not to every entity in the group. Replace the default
`/lovelace/ROOM` alert and recovery URLs with valid dashboard or deep links for
your installation.

## Validation

Install the test dependency and run the static blueprint checks with:

```bash
python3 -m pip install -r requirements-test.txt
python3 -m unittest discover -s tests -v
```

## Troubleshooting

- Check the entity state in **Developer tools → States** and confirm it matches
  the configured issue state.
- Confirm that selected mobile devices expose the expected service. The
  blueprint derives it as `notify.mobile_app_<device_name>` from the Companion
  App device name. After renaming a device, reload the device list and select it
  again; check **Developer tools → Actions** for the exact service.
- If the automation does not run its actions, test the Trigger Conditions
  independently in the automation editor.

## License

MIT License. See [LICENSE](LICENSE).
