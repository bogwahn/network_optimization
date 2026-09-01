"""Protocol interfaces for WAN monitoring."""

from typing import Protocol

from .domain import IncidentBundle, ProbeLayerResult, WanMonitorConfig, WanState


class WanProbe(Protocol):
    """Interface for a connectivity probe."""

    @property
    def layer(self) -> str:
        """Probe layer name (lan, wan, dns, http)."""
        ...

    def run(self, target: str) -> ProbeLayerResult:
        """Execute the probe against a target."""
        ...


class WanReporter(Protocol):
    """Interface for reporting monitor events."""

    def report_cycle(self, state: WanState, probe_results: list[ProbeLayerResult]) -> None:
        """Report results from a monitoring cycle."""
        ...

    def report_incident(self, bundle: IncidentBundle) -> None:
        """Report a full incident diagnostics bundle."""
        ...

    def report_error(self, error: str) -> None:
        """Report an error."""
        ...


class IncidentCollector(Protocol):
    """Interface for collecting deep diagnostics."""

    def collect(
        self,
        config: WanMonitorConfig,
        state: WanState,
        trigger: str,
        probe_results: list[ProbeLayerResult],
        led_snapshot: "LedSnapshot | None" = None,
    ) -> IncidentBundle:
        ...


class IncidentClassifier(Protocol):
    """Interface for classifying incidents."""

    def classify(self, bundle: IncidentBundle) -> "ClassificationResult":
        ...


from .domain import ClassificationResult, LedSnapshot  # noqa: E402
