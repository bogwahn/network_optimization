"""Reporters for WAN monitor events."""

from __future__ import annotations

import json
import os
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .domain import IncidentBundle, ProbeLayerResult, WanState
from .interfaces import WanReporter


class JsonLogReporter(WanReporter):
    """Structured JSONL logging."""

    def __init__(self, log_file: str, incident_log_file: str | None = None):
        self.log_file = Path(log_file).expanduser()
        self.incident_log_file = Path(incident_log_file).expanduser() if incident_log_file else None
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        if self.incident_log_file:
            self.incident_log_file.parent.mkdir(parents=True, exist_ok=True)

    def report_cycle(self, state: WanState, probe_results: list[ProbeLayerResult]) -> None:
        entry = {
            "type": "cycle",
            "timestamp": time.time(),
            "state": state.value,
            "probes": [asdict(result) for result in probe_results],
            "pid": os.getpid(),
        }
        self._append(self.log_file, entry)

    def report_incident(self, bundle: IncidentBundle) -> None:
        entry = self._bundle_to_dict(bundle)
        target = self.incident_log_file or self.log_file
        self._append(target, entry)

    def report_error(self, error: str) -> None:
        entry = {"type": "error", "timestamp": time.time(), "error": error, "pid": os.getpid()}
        self._append(self.log_file, entry)

    def _append(self, path: Path, entry: dict[str, Any]) -> None:
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")

    def _bundle_to_dict(self, bundle: IncidentBundle) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "type": "incident",
            "timestamp": bundle.timestamp,
            "trigger": bundle.trigger,
            "state": bundle.state.value,
            "probe_results": [asdict(result) for result in bundle.probe_results],
            "errors": bundle.errors,
            "routing": bundle.routing,
            "interfaces": bundle.interfaces,
            "latency_matrix": bundle.latency_matrix,
            "dns": bundle.dns,
            "macos_logs": bundle.macos_logs,
            "pid": os.getpid(),
        }
        if bundle.led_snapshot:
            payload["led_snapshot"] = {
                "reported_leds": bundle.led_snapshot.reported_leds,
                "note": bundle.led_snapshot.note,
                "ont_scrape": bundle.led_snapshot.ont_scrape,
                "gateway_scrape": bundle.led_snapshot.gateway_scrape,
            }
        if bundle.classification:
            payload["classification"] = {
                "classification": bundle.classification.classification.value,
                "recommended_action": bundle.classification.recommended_action,
                "confidence": bundle.classification.confidence,
                "evidence": bundle.classification.evidence,
            }
        return payload


class StdoutReporter(WanReporter):
    """Human-readable console reporter."""

    def report_cycle(self, state: WanState, probe_results: list[ProbeLayerResult]) -> None:
        icon = {
            WanState.HEALTHY: "OK",
            WanState.DEGRADED: "DEGRADED",
            WanState.WAN_DOWN: "WAN_DOWN",
            WanState.INCIDENT: "INCIDENT",
        }.get(state, state.value.upper())
        failed = [r for r in probe_results if not r.success]
        summary = f"[{icon}] {len(probe_results) - len(failed)}/{len(probe_results)} probes passed"
        if failed:
            summary += " | failed: " + ", ".join(f"{r.layer}:{r.target}" for r in failed)
        print(summary)

    def report_incident(self, bundle: IncidentBundle) -> None:
        print(f"INCIDENT trigger={bundle.trigger} state={bundle.state.value}")
        if bundle.led_snapshot and bundle.led_snapshot.reported_leds:
            print(f"  LEDs: {', '.join(bundle.led_snapshot.reported_leds)}")
        if bundle.classification:
            print(f"  classification={bundle.classification.classification.value}")
            print(f"  action={bundle.classification.recommended_action}")

    def report_error(self, error: str) -> None:
        print(f"ERROR: {error}")


class CompositeReporter(WanReporter):
    """Delegate to multiple reporters."""

    def __init__(self, reporters: list[WanReporter]):
        self.reporters = reporters

    def report_cycle(self, state: WanState, probe_results: list[ProbeLayerResult]) -> None:
        for reporter in self.reporters:
            reporter.report_cycle(state, probe_results)

    def report_incident(self, bundle: IncidentBundle) -> None:
        for reporter in self.reporters:
            reporter.report_incident(bundle)

    def report_error(self, error: str) -> None:
        for reporter in self.reporters:
            reporter.report_error(error)
