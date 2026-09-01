"""WanMonitorController orchestration."""

from __future__ import annotations

import time

from .classifier import WanIncidentClassifier
from .diagnostics import IncidentDiagnosticsCollector
from .domain import IncidentBundle, LedSnapshot, WanMonitorConfig, WanState
from .interfaces import WanReporter
from .probes import evaluate_state, run_probe_suite


class WanMonitorController:
    """Orchestrates WAN probe cycles, incidents, and classification."""

    def __init__(
        self,
        config: WanMonitorConfig,
        reporter: WanReporter,
        collector: IncidentDiagnosticsCollector | None = None,
        classifier: WanIncidentClassifier | None = None,
    ):
        self.config = config
        self.reporter = reporter
        self.collector = collector or IncidentDiagnosticsCollector()
        self.classifier = classifier or WanIncidentClassifier()
        self._last_state = WanState.HEALTHY
        self._last_incident_at = 0.0

    def run_once(self) -> tuple[WanState, list]:
        probe_results = run_probe_suite(self.config.probes, self.config.topology)
        state, _, _ = evaluate_state(probe_results)
        self.reporter.report_cycle(state, probe_results)

        if self._should_collect_incident(state):
            bundle = self.handle_incident(
                trigger="auto_state_transition",
                probe_results=probe_results,
                state=state,
            )
            self._last_incident_at = time.time()
            return state, probe_results if bundle is None else probe_results

        self._last_state = state
        return state, probe_results

    def run_watch(self) -> None:
        while True:
            try:
                self.run_once()
                time.sleep(self.config.interval)
            except KeyboardInterrupt:
                print("\nWAN monitor stopped by user")
                break
            except Exception as exc:
                self.reporter.report_error(str(exc))
                time.sleep(self.config.interval)

    def handle_incident(
        self,
        trigger: str,
        probe_results: list | None = None,
        state: WanState | None = None,
        led_snapshot: LedSnapshot | None = None,
    ) -> IncidentBundle:
        if probe_results is None:
            probe_results = run_probe_suite(self.config.probes, self.config.topology)
        if state is None:
            state, _, _ = evaluate_state(probe_results)

        bundle = self.collector.collect(
            config=self.config,
            state=state,
            trigger=trigger,
            probe_results=probe_results,
            led_snapshot=led_snapshot,
        )
        bundle.classification = self.classifier.classify(bundle)
        self.reporter.report_incident(bundle)
        self._last_state = state
        return bundle

    def _should_collect_incident(self, state: WanState) -> bool:
        if state not in (WanState.WAN_DOWN, WanState.INCIDENT):
            return False
        if self._last_state == state:
            return False
        cooldown = self.config.watch.incident_cooldown_seconds
        if time.time() - self._last_incident_at < cooldown:
            return False
        return True
