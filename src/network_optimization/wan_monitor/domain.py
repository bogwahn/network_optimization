"""Domain models for WAN monitoring."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class WanState(Enum):
    """Overall WAN connectivity state."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    WAN_DOWN = "wan_down"
    INCIDENT = "incident"


class Classification(Enum):
    """Root-cause classification for an incident."""

    FIBER_PLANT = "fiber_plant"
    ONT_CPE = "ont_cpe"
    GATEWAY_WAN = "gateway_wan"
    MESH_LAN = "mesh_lan"
    LED_FALSE_POSITIVE = "led_false_positive"
    NEW_INSTALL_DEFECT = "new_install_defect"
    UNKNOWN = "unknown"


@dataclass
class ProbeLayerResult:
    """Result from a single probe layer."""

    layer: str
    target: str
    success: bool
    message: str
    details: dict[str, Any] | None = None


@dataclass
class LedSnapshot:
    """User-reported or scraped LED state."""

    reported_leds: list[str] = field(default_factory=list)
    ont_scrape: dict[str, Any] | None = None
    gateway_scrape: dict[str, Any] | None = None
    note: str | None = None


@dataclass
class ClassificationResult:
    """Output of the incident classifier."""

    classification: Classification
    recommended_action: str
    confidence: str
    evidence: list[str] = field(default_factory=list)


@dataclass
class IncidentBundle:
    """Deep diagnostics collected during an incident."""

    timestamp: float
    trigger: str
    state: WanState
    probe_results: list[ProbeLayerResult]
    led_snapshot: LedSnapshot | None = None
    routing: dict[str, Any] | None = None
    interfaces: dict[str, Any] | None = None
    latency_matrix: dict[str, Any] | None = None
    dns: dict[str, Any] | None = None
    macos_logs: list[str] | None = None
    classification: ClassificationResult | None = None
    errors: list[str] = field(default_factory=list)


@dataclass
class TopologyConfig:
    """Network topology configuration."""

    service_type: str = "fiber_ont"
    ont_admin_url: str = "http://192.168.1.1"
    ont_critical_leds: list[str] = field(default_factory=lambda: ["los", "alarm"])
    gateway_admin_url: str = "http://192.168.100.1"
    gateway_lan_ip: str = "192.168.1.1"
    gateway_critical_leds: list[str] = field(default_factory=lambda: ["online", "internet"])
    mesh_brand: str = "other"
    mesh_primary_node_ip: str | None = None


@dataclass
class ProbesConfig:
    """Probe target configuration."""

    lan_targets: list[str] = field(default_factory=lambda: ["192.168.1.1"])
    wan_targets: list[str] = field(default_factory=lambda: ["1.1.1.1", "8.8.8.8"])
    dns_hosts: list[str] = field(default_factory=lambda: ["google.com"])
    http_urls: list[str] = field(default_factory=lambda: ["https://example.com"])
    nas_target: str = "192.168.1.174"


@dataclass
class WatchConfig:
    """Watch-mode runtime configuration."""

    interval_seconds: int = 60
    incident_cooldown_seconds: int = 300
    diagnostics_level: str = "extended"
    log_file: str = "~/Library/Logs/WanMonitor/events.jsonl"
    incident_log_file: str = "~/Library/Logs/WanMonitor/incidents.jsonl"
    report_dir: str = "~/Library/Logs/WanMonitor/reports"
    verbose: bool = False


@dataclass
class WanMonitorConfig:
    """Full WAN monitor configuration."""

    topology: TopologyConfig = field(default_factory=TopologyConfig)
    probes: ProbesConfig = field(default_factory=ProbesConfig)
    watch: WatchConfig = field(default_factory=WatchConfig)

    @property
    def interval(self) -> int:
        return self.watch.interval_seconds

    @property
    def diagnostics_level(self) -> str:
        return self.watch.diagnostics_level

    @property
    def verbose(self) -> bool:
        return self.watch.verbose
