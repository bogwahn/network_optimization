"""Unit tests for WAN monitor."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from network_optimization.wan_monitor.classifier import WanIncidentClassifier
from network_optimization.wan_monitor.config_loader import load_config
from network_optimization.wan_monitor.domain import (
    Classification,
    IncidentBundle,
    LedSnapshot,
    ProbeLayerResult,
    WanState,
)
from network_optimization.wan_monitor.probes import evaluate_state
from network_optimization.wan_monitor.report_generator import (
    generate_spectrum_report,
    load_incidents,
    should_generate_report,
)
from network_optimization.wan_monitor.share_guard import should_skip_share_repair


class TestEvaluateState(unittest.TestCase):
    def test_healthy_when_all_layers_pass(self):
        results = [
            ProbeLayerResult("lan", "192.168.1.1", True, "ok"),
            ProbeLayerResult("wan", "1.1.1.1", True, "ok"),
            ProbeLayerResult("dns", "google.com", True, "ok"),
            ProbeLayerResult("http", "https://example.com", True, "ok"),
        ]
        state, failures, _ = evaluate_state(results)
        self.assertEqual(state, WanState.HEALTHY)
        self.assertEqual(failures, 0)

    def test_wan_down_when_wan_and_dns_fail(self):
        results = [
            ProbeLayerResult("lan", "192.168.1.1", True, "ok"),
            ProbeLayerResult("wan", "1.1.1.1", False, "fail"),
            ProbeLayerResult("dns", "google.com", False, "fail"),
        ]
        state, _, _ = evaluate_state(results)
        self.assertEqual(state, WanState.WAN_DOWN)

    def test_incident_when_lan_fails(self):
        results = [ProbeLayerResult("lan", "192.168.1.1", False, "fail")]
        state, _, _ = evaluate_state(results)
        self.assertEqual(state, WanState.INCIDENT)


class TestClassifier(unittest.TestCase):
    def setUp(self):
        self.classifier = WanIncidentClassifier()

    def test_fiber_plant_when_lan_ok_wan_fail_and_ont_los(self):
        bundle = IncidentBundle(
            timestamp=1.0,
            trigger="manual",
            state=WanState.WAN_DOWN,
            probe_results=[
                ProbeLayerResult("lan", "192.168.1.1", True, "ok"),
                ProbeLayerResult("wan", "1.1.1.1", False, "fail"),
            ],
            led_snapshot=LedSnapshot(reported_leds=["ont_los"]),
        )
        result = self.classifier.classify(bundle)
        self.assertEqual(result.classification, Classification.FIBER_PLANT)

    def test_led_false_positive_when_probes_ok_but_led_reported(self):
        bundle = IncidentBundle(
            timestamp=1.0,
            trigger="manual",
            state=WanState.HEALTHY,
            probe_results=[
                ProbeLayerResult("lan", "192.168.1.1", True, "ok"),
                ProbeLayerResult("lan", "192.168.1.174", True, "ok"),
                ProbeLayerResult("wan", "1.1.1.1", True, "ok"),
                ProbeLayerResult("dns", "google.com", True, "ok"),
                ProbeLayerResult("http", "https://example.com", True, "ok"),
            ],
            led_snapshot=LedSnapshot(reported_leds=["gateway_internet"]),
        )
        result = self.classifier.classify(bundle)
        self.assertEqual(result.classification, Classification.LED_FALSE_POSITIVE)


class TestReportGenerator(unittest.TestCase):
    def test_should_generate_after_three_incidents(self):
        incidents = [{"type": "incident", "timestamp": 1.0}] * 3
        self.assertTrue(should_generate_report(incidents))

    def test_generate_report_writes_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            incidents = [
                {
                    "type": "incident",
                    "timestamp": 1_700_000_000.0,
                    "trigger": "manual",
                    "state": "wan_down",
                    "classification": {
                        "classification": "fiber_plant",
                        "recommended_action": "Call Spectrum",
                    },
                    "led_snapshot": {"reported_leds": ["ont_los"]},
                }
            ]
            report_path = generate_spectrum_report(incidents, tmp)
            self.assertTrue(report_path.exists())
            content = report_path.read_text(encoding="utf-8")
            self.assertIn("Spectrum Incident Report", content)
            self.assertIn("fiber_plant", content)


class TestShareGuard(unittest.TestCase):
    def test_skip_share_repair_on_wan_down(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "events.jsonl"
            log_file.write_text(
                json.dumps({"type": "cycle", "state": "wan_down"}) + "\n",
                encoding="utf-8",
            )
            self.assertTrue(should_skip_share_repair(str(log_file)))


class TestConfigLoader(unittest.TestCase):
    def test_load_default_yaml(self):
        config = load_config()
        self.assertEqual(config.topology.service_type, "cellular_router")
        self.assertIn("192.168.1.1", config.probes.lan_targets)


class TestIncidentLogIO(unittest.TestCase):
    def test_load_incidents_filters_non_incident_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "incidents.jsonl"
            log_file.write_text(
                "\n".join(
                    [
                        json.dumps({"type": "cycle", "state": "healthy"}),
                        json.dumps({"type": "incident", "timestamp": 1.0, "trigger": "manual"}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            incidents = load_incidents(str(log_file))
            self.assertEqual(len(incidents), 1)


if __name__ == "__main__":
    unittest.main()
