import re
import unittest
from pathlib import Path

import yaml


BLUEPRINT = Path(__file__).parents[1] / "blueprints/automation/binary-sensor-alert.yaml"


class BlueprintTest(unittest.TestCase):
    def test_blueprint_structure_and_inputs(self):
        class Loader(yaml.SafeLoader):
            pass

        Loader.add_constructor("!input", lambda loader, node: loader.construct_scalar(node))

        source = BLUEPRINT.read_text(encoding="utf-8")
        document = yaml.load(source, Loader=Loader)
        blueprint = document["blueprint"]

        self.assertEqual(blueprint["domain"], "automation")
        self.assertIn("input", blueprint)
        self.assertIn("triggers", document)
        self.assertIn("actions", document)

        declared_inputs = set()
        for section in blueprint["input"].values():
            declared_inputs.update(section.get("input", {}))
        referenced_inputs = set(re.findall(r"!input\s+([A-Za-z0-9_]+)", source))
        self.assertTrue(
            referenced_inputs <= declared_inputs,
            referenced_inputs - declared_inputs,
        )
        self.assertNotIn("initially_triggered_at", source)

    def test_recovery_keeps_issue_and_recovery_timestamps_distinct(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("alert_triggered_at", source)
        self.assertIn("alert_trigger_state", source)
        self.assertIn("alert_trigger_area", source)
        self.assertIn("issue_time", source)
        self.assertIn("recovery_time", source)
        self.assertIn("duration", source)
        self.assertNotIn("trigger_last_changed", source)
        self.assertNotIn("{{ trigger_state }}", source)
        self.assertNotIn("{{ trigger_area }}", source)

    def test_issue_timestamp_uses_issue_state_transition(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("{{ trigger.to_state.last_changed", source)
        self.assertNotIn("{{ trigger.from_state.last_changed", source)

    def test_recovery_time_is_rendered_after_recovery_timestamp(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn(
            'sequence:\n          - variables:\n              friendly_name: "{{ notification_friendly_name }}"\n'
            '              issue_time: "{{ as_local(as_datetime(issue_started_at)).strftime(\'%H:%M\') }}"',
            source,
        )
        self.assertIn(
            "recovery_started_at: >-\n                {{ expand(trigger_entities)",
            source,
        )
        self.assertIn(
            "recovery_time: \"{{ as_local(as_datetime(recovery_started_at))",
            source,
        )

    def test_times_are_formatted_in_home_assistant_local_timezone(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertNotIn("timestamp_custom('%H:%M', true)", source)
        self.assertEqual(source.count("as_local(as_datetime("), 4)

    def test_recovery_is_observed_inside_the_episode(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertEqual(
            len(re.findall(r"^    id: delete_notification$", source, re.MULTILINE)),
            0,
        )
        self.assertEqual(len(re.findall(r"^  - trigger: state$", source, re.MULTILINE)), 1)
        self.assertEqual(source.count("wait_for_trigger:"), 2)
        self.assertIn('timeout:\n      seconds: "{{ alert_detection_delay_seconds }}"', source)
        self.assertIn('for: !input recovery_detection_delay', source)
        self.assertIn("alert_sent and recovery_detected | default(false)", source)

    def test_alert_is_not_sent_when_recovery_precedes_alert_delay(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("Recovery occurred before the alert delay elapsed.", source)
        self.assertIn("alert_delay_elapsed: \"{{ not wait.completed }}\"", source)

    def test_recovery_ignores_unknown_and_unavailable_states(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("rejectattr('state', 'in', ['unknown', 'unavailable'])", source)

    def test_concurrency_is_explicit(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("mode: single", source)
        self.assertIn("max: 2", source)
        self.assertIn("max_exceeded: silent", source)

    def test_aggregate_episode_waits_for_all_entities_to_recover(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertGreaterEqual(source.count("trigger: template"), 2)
        self.assertIn("rejectattr('state', 'eq', issue_state)", source)
        self.assertIn("rejectattr('state', 'in', ['unknown', 'unavailable'])", source)
        self.assertIn("length == (entities | length)", source)

    def test_recovery_interrupts_repeat_and_uses_entity_timestamps(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("wait.completed", source)
        self.assertIn("recovery_watch_timeout_seconds", source)
        self.assertIn("map(attribute='last_changed')", source)
        self.assertIn("| max }}", source)

    def test_recovery_state_is_explicitly_carried_out_of_repeat(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("recovery_detected: false", source)
        self.assertIn("recovery_detected: \"{{ wait.completed }}\"", source)
        self.assertIn("recovery_before_alert: \"{{ wait.completed }}\"", source)
        self.assertIn("alert_delay_elapsed: \"{{ not wait.completed }}\"", source)
        self.assertIn("value_template: \"{{ recovery_before_alert }}\"", source)
        self.assertIn("value_template: \"{{ alert_delay_elapsed }}\"", source)
        self.assertIn(
            "until:\n                - >-\n                  {{ recovery_detected or",
            source,
        )
        self.assertIn(
            "{{ alert_sent and recovery_detected | default(false) }}",
            source,
        )
        self.assertGreaterEqual(source.count("  - choose:\n      - conditions:"), 3)

    def test_notification_groups_use_platform_specific_icons(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("icon: mdi:alert-outline", source)
        self.assertIn("icon: mdi:cellphone-message", source)
        self.assertIn("icon: mdi:android", source)
        self.assertIn("icon: mdi:apple-ios", source)

    def test_notification_controls_are_per_channel(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        for channel in (
            "notification_hass_for_alert",
            "notification_mobile_for_alert",
            "notification_custom_for_alert",
        ):
            self.assertIn(f"{channel}:", source)
        for channel in (
            "notification_hass_for_recovery",
            "notification_mobile_for_recovery",
            "notification_custom_for_recovery",
        ):
            self.assertIn(f"{channel}:", source)
        self.assertNotIn("send_alert_notification: !input", source)
        self.assertNotIn("send_recovery_notification: !input", source)
        self.assertNotIn("notify_hass_panel: !input", source)
        for label in (
            "Home Assistant Notifications for Alert",
            "Home Assistant Notifications for Recovery",
            "Mobile Notifications for Alert",
            "Mobile Notifications for Recovery",
            "Custom Notifications for Alert",
            "Custom Notifications for Recovery",
        ):
            self.assertIn(f"name: ✅ {label}", source)

    def test_notification_restrictions_are_per_channel(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        for condition_name in (
            "notification_hass_conditions",
            "notification_mobile_conditions",
            "notification_custom_conditions",
        ):
            self.assertIn(f"{condition_name}:", source)
            self.assertIn(f"!input {condition_name}", source)

    def test_repeat_interval_controls_repeating_notifications(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertNotIn("        repeat_notification:", source)
        self.assertNotIn("  repeat_notification: !input", source)
        self.assertIn("alert_repeat_interval:", source)
        self.assertNotIn("time_between_repeat_notification", source)
        self.assertIn("repeat_delay_seconds > 0", source)

    def test_trigger_conditions_gate_the_whole_automation(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("conditions: !input conditions", source)
        self.assertIn("conditions:\n  - condition: !input conditions", source)
        self.assertNotIn("condition_send_notification", source)

    def test_alert_clear_input_uses_recovery_terminology(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("clean_alert_on_recovery:", source)
        self.assertIn("name: 🗑️ Clean Alert on Recovery", source)
        self.assertNotIn("delete_notification: !input", source)

    def test_alert_timing_labels_are_explicit(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("name: ⏰ Alert Detection Delay", source)
        self.assertIn("name: ⏳ Alert Repeat Interval", source)
        self.assertIn("name: ⌛ Alert Episode Timeout", source)

    def test_trigger_labels_are_explicit(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("name: 🟢 1. Trigger Setup", source)
        self.assertIn("name: 🤖 Trigger Entities", source)
        self.assertIn("name: 📣 Aggregate Entities", source)
        self.assertIn("name: ⚠️ Issue State", source)

    def test_sections_and_hooks_use_approved_names(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        for section in (
            "trigger_setup:",
            "trigger_conditions:",
            "alert_configuration:",
            "recovery_configuration:",
            "home_assistant_notifications:",
            "mobile_notifications:",
            "custom_notifications:",
            "hooks_actions:",
        ):
            self.assertIn(section, source)
        self.assertIn("default: !input hook_action_on_issue", source)
        self.assertIn("default: !input hook_action_on_alert", source)
        self.assertIn("default: !input hook_action_on_recovery", source)
        self.assertNotIn("Notification Restrictions", source)

    def test_requested_input_defaults(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("aggregate_entities:\n          name:", source)
        self.assertIn("alert_notification_url:\n          name:", source)
        self.assertIn("alert_detection_delay:\n          name:", source)
        self.assertIn("alert_repeat_interval:\n          name:", source)
        self.assertIn("recovery_notification_url:\n          name:", source)
        self.assertIn("recovery_detection_delay:\n          name:", source)
        self.assertIn("android_notification_persistent:\n          name:", source)
        self.assertIn('default: ""', source)
        self.assertIn("minutes: 15", source)
        self.assertIn("minutes: 5", source)
        self.assertIn("seconds: 0", source)
        self.assertIn("default: true", source)

    def test_additional_notification_labels_are_explicit(self):
        source = BLUEPRINT.read_text(encoding="utf-8")

        self.assertIn("name: 🟢 7. Custom Notifications", source)
        self.assertIn("name: 🔔 Custom Notification Targets", source)


if __name__ == "__main__":
    unittest.main()
