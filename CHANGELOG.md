# Changelog

All notable changes to this project will be documented in this file.

## [0.6.0] - 2027-01-01

### Added

- Added the `duration` template variable representing elapsed time in the issue state (live duration during alerts, final duration upon recovery).

### Fixed

- Fixed template variable scoping in recovery actions so `recovery_time`, `issue_time`, and `friendly_name` are correctly available without warnings.

## [0.5.1] - 2026-12-21

### Fixed

- Make the friendly name and issue time explicitly available in the recovery
  notification context.

### Changed

- Lowercase friendly names in the default alert and recovery messages.

## [0.5.0] - 2026-12-18

### Added

- Added optional global alert and recovery notification guards, evaluated at
  delivery time before channel-specific notification conditions.
- Added separate mobile-device and custom-notification-target selections for
  alert and recovery events.
- Empty event-specific selections fall back to the existing shared targets for
  backward compatibility.

## [0.4.2] - 2026-12-04

### Fixed

- Route alert-delay completion and recovery through explicit state variables,
  stopping alert repeats and selecting the recovery branch after recovery.
- Fix repeat termination so recovery and episode timeout are alternative exit
  conditions rather than simultaneous requirements.
- Execute the recovery branch in a separate choice after the alert branch, so
  a detected recovery is not skipped by the first matching choice.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v1.0.0/spec.version.html).

## [0.4.1] - 2026-12-03

### Fixed

- Set the automation concurrency limit to the minimum value accepted by Home
  Assistant while retaining `mode: single` behavior.

## [0.4.0] - 2026-12-03

### Added

- Added separate hooks for issue entry, alert delivery, and recovery.
- Added aggregated recovery handling that waits for all selected entities.

### Changed

- Renamed blueprint sections, inputs, hooks, and alert template variables for
  consistent alert, recovery, notification, and hook terminology.
- Changed aggregated episodes to single-run concurrency so additional entities
  entering the issue state do not restart an active episode.
- Recovery now interrupts repeating alerts as soon as all selected entities
  recover for the configured delay.
- Updated default aggregation, alert timing, recovery timing, URLs, and Android
  persistence settings.
- Kept trigger conditions as global automation conditions.

### Fixed

- Recovery is only processed after an alert episode has sent its alert branch.
- Recovery timestamps use the latest selected entity transition as the primary
  value instead of the current execution time.
- Documented and tested `unknown` and `unavailable` recovery states.

## [0.3.0] - 2026-12-03

### Added

- Independent alert and recovery notification controls for Home Assistant,
  mobile, and additional notification channels.
- Per-channel notification restrictions.

### Changed

- Reorganized the blueprint editor into numbered Trigger Setup, Trigger
  Conditions, Alert Configuration, Recovery Configuration, notification
  channel, platform option, and Custom Actions groups.
- Renamed and clarified user-facing inputs for trigger, alert timing, recovery
  cleanup, notification channels, and additional notification targets.
- Moved Trigger Conditions to the automation-level condition gate, so they
  prevent alert, recovery, cleanup, and custom actions.
- Replaced the repeat toggle with `Alert Repeat Interval`; zero disables
  repeated alerts.
- Consolidated recovery state detection into one transition trigger and
  improved channel-specific cleanup behavior.
- Replaced the shared Home Assistant notification toggle with per-channel
  alert and recovery controls.
- Renamed blueprint sections, inputs, hooks, and alert template variables to
  use consistent alert, recovery, notification, and hook terminology.
- Changed aggregated episodes to single-run concurrency so additional entities
  entering the issue state do not restart an active episode.
- Made aggregated recovery wait for all selected entities to recover and
  interrupt repeating alerts as soon as recovery completes.
- Updated default alert, recovery, aggregation, persistence, and notification
  timing values.

### Fixed

- Prevented redundant same-state recovery trigger definitions.
- Ensure generated alert and recovery notification titles are never null when
  optional title inputs are empty or absent from existing automations.
- Preserve recovery timestamps from the latest selected entity transition
  instead of using the current execution time as the primary value.

## [0.2.10] - 2026-12-01

### Changed

- Documented all available template variables in notification title and
  message input descriptions, including the formatted `issue_time` and
  `recovery_time` variables.

## [0.2.9] - 2026-12-01

### Fixed

- Use numeric fallback timestamps in default notification templates to prevent
  `timestamp_custom` errors when recovery context is unavailable.

## [0.2.8] - 2026-12-01

### Fixed

- Added recovery-action fallbacks and local template context to prevent missing
  variable warnings and invalid recovery timestamps.

### Changed

- Expanded blueprint help text and documented template variables in message
  inputs.

## [0.2.7] - 2026-12-01

### Fixed

- Made notification template variables available in the shared automation
  variable scope, preventing missing-variable warnings for recovery messages.

## [0.2.6] - 2026-12-01

### Fixed

- Remove invalid reorder option for notify_mobile_devices

## [0.2.5] - 2026-12-01

### Fixed

- Correct selector reorder option spelling

## [0.2.4] - 2026-12-01

### Added

- Separate `issue_started_at` and `recovery_started_at` timestamps for alert
  and recovery notification templates.
- Automated YAML and blueprint input validation tests.

### Changed

- Default notification times now use the concise `HH:MM` format.
- Recovery messages identify the configured issue state instead of the final
  recovered state.
- Expanded project documentation and Python-focused `.gitignore` rules.

## [0.2.3] - 2026-11-30

### Fixed

- Correct filters to expose the entity selector in the Home Assistant blueprint UI.

## [0.2.2] - 2026-11-30

### Fixed

- Exposed the entity selector correctly in the Home Assistant blueprint UI.

## [0.2.1] - 2026-11-30

### Fixed

- Corrected the recovery notification repeat action for mobile devices so the blueprint loads successfully.

## [0.2.0] - 2026-11-29

### Added

- Separate or aggregated notifications for groups of binary sensors and input booleans.
- Entity context in default alert and recovery notifications, including area and last-changed time.
- Optional persistent recovery notifications with a dedicated notification identifier.

### Changed

- Repeating alert episodes are bounded by a configurable maximum duration.
- Empty and short duration settings are handled safely.
- Recovery cleanup ignores `unknown` and `unavailable` entity states.
- Documentation and Companion App notification service guidance were clarified.

## [0.1.0] - 2026-11-27

### Added

- Initial public release of the Binary Sensor Alert automation blueprint.
- Delayed and repeating notifications for binary sensors and input booleans.
- Home Assistant persistent, mobile, and other notify targets.
- Optional notification clearing after recovery.
- Additional conditions, custom actions, and mobile notification options.
