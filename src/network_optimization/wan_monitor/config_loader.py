"""Configuration loader for WAN monitor."""

from __future__ import annotations

import json
from pathlib import Path

from .domain import ProbesConfig, TopologyConfig, WanMonitorConfig, WatchConfig


def _expand_path(value: str) -> str:
    return str(Path(value).expanduser())


def _default_config_path() -> Path:
    repo_root = Path(__file__).resolve().parents[3]
    yaml_path = repo_root / "config" / "wan_monitor.yaml"
    json_path = repo_root / "config" / "wan_monitor.json"
    if yaml_path.exists():
        try:
            import yaml  # noqa: F401
        except ImportError:
            return json_path
        return yaml_path
    return json_path


def load_config(path: str | Path | None = None) -> WanMonitorConfig:
    """Load WAN monitor configuration from YAML or JSON."""
    config_path = Path(path).expanduser() if path else _default_config_path()
    if not config_path.exists():
        return WanMonitorConfig()

    raw = _load_raw(config_path)
    topology_raw = raw.get("topology", {})
    probes_raw = raw.get("probes", {})
    watch_raw = raw.get("watch", {})

    ont = topology_raw.get("ont", {})
    gateway = topology_raw.get("gateway", {})
    mesh = topology_raw.get("mesh", {})

    topology = TopologyConfig(
        service_type=topology_raw.get("service_type", "fiber_ont"),
        ont_admin_url=ont.get("admin_url", "http://192.168.1.1"),
        ont_critical_leds=list(ont.get("critical_leds", ["los", "alarm"])),
        gateway_admin_url=gateway.get("admin_url", "http://192.168.100.1"),
        gateway_lan_ip=gateway.get("lan_ip", "192.168.1.1"),
        gateway_critical_leds=list(gateway.get("critical_leds", ["online", "internet"])),
        mesh_brand=mesh.get("brand", "other"),
        mesh_primary_node_ip=mesh.get("primary_node_ip"),
    )

    probes = ProbesConfig(
        lan_targets=list(probes_raw.get("lan_targets", ["192.168.1.1"])),
        wan_targets=list(probes_raw.get("wan_targets", ["1.1.1.1", "8.8.8.8"])),
        dns_hosts=list(probes_raw.get("dns_hosts", ["google.com"])),
        http_urls=list(probes_raw.get("http_urls", ["https://example.com"])),
        nas_target=probes_raw.get("nas_target", "192.168.1.174"),
    )

    watch = WatchConfig(
        interval_seconds=int(watch_raw.get("interval_seconds", 60)),
        incident_cooldown_seconds=int(watch_raw.get("incident_cooldown_seconds", 300)),
        diagnostics_level=watch_raw.get("diagnostics_level", "extended"),
        log_file=_expand_path(watch_raw.get("log_file", "~/Library/Logs/WanMonitor/events.jsonl")),
        incident_log_file=_expand_path(
            watch_raw.get("incident_log_file", "~/Library/Logs/WanMonitor/incidents.jsonl")
        ),
        report_dir=_expand_path(watch_raw.get("report_dir", "~/Library/Logs/WanMonitor/reports")),
        verbose=bool(watch_raw.get("verbose", False)),
    )

    return WanMonitorConfig(topology=topology, probes=probes, watch=watch)


def _load_raw(config_path: Path) -> dict:
    text = config_path.read_text(encoding="utf-8")
    if config_path.suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml
        except ImportError as exc:
            raise RuntimeError(
                "PyYAML is required to load YAML config. Install with: pip install pyyaml"
            ) from exc
        data = yaml.safe_load(text)
        return data or {}
    return json.loads(text)
