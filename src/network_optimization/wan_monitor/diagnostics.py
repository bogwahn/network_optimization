"""Deep diagnostics collection for WAN incidents."""

from __future__ import annotations

import subprocess
import time
from typing import Any

from .domain import IncidentBundle, LedSnapshot, ProbeLayerResult, WanMonitorConfig, WanState
from .scrapers import scrape_gateway_admin, scrape_ont_admin


class IncidentDiagnosticsCollector:
    """Collects extended diagnostics during an incident."""

    def collect(
        self,
        config: WanMonitorConfig,
        state: WanState,
        trigger: str,
        probe_results: list[ProbeLayerResult],
        led_snapshot: LedSnapshot | None = None,
    ) -> IncidentBundle:
        errors: list[str] = []
        snapshot = led_snapshot or LedSnapshot()

        snapshot.ont_scrape = self._safe_scrape(
            scrape_ont_admin,
            config.topology.ont_admin_url,
            errors,
            "ont admin scrape",
        )
        snapshot.gateway_scrape = self._safe_scrape(
            scrape_gateway_admin,
            config.topology.gateway_admin_url,
            errors,
            "gateway admin scrape",
        )

        routing = self._run_command(["netstat", "-rn"], errors, "netstat")
        interfaces = {
            "ifconfig": self._run_command(["ifconfig"], errors, "ifconfig"),
            "hardware_ports": self._run_command(
                ["networksetup", "-listallhardwareports"],
                errors,
                "networksetup",
            ),
        }
        latency_matrix = self._latency_matrix(config, errors)
        dns = self._dns_checks(config, errors)
        macos_logs = self._macos_network_logs(errors)

        return IncidentBundle(
            timestamp=time.time(),
            trigger=trigger,
            state=state,
            probe_results=probe_results,
            led_snapshot=snapshot,
            routing={"raw": routing} if routing else None,
            interfaces=interfaces,
            latency_matrix=latency_matrix,
            dns=dns,
            macos_logs=macos_logs,
            errors=errors,
        )

    def _safe_scrape(self, func, url: str, errors: list[str], label: str) -> dict[str, Any] | None:
        try:
            return func(url)
        except Exception as exc:
            errors.append(f"{label} failed: {exc}")
            return None

    def _run_command(self, cmd: list[str], errors: list[str], label: str) -> str | None:
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            if result.returncode != 0 and not result.stdout:
                errors.append(f"{label} failed: {result.stderr.strip()}")
                return None
            return result.stdout
        except Exception as exc:
            errors.append(f"{label} failed: {exc}")
            return None

    def _latency_matrix(self, config: WanMonitorConfig, errors: list[str]) -> dict[str, Any]:
        targets: list[str] = []
        targets.extend(config.probes.lan_targets)
        if config.probes.nas_target:
            targets.append(config.probes.nas_target)
        targets.extend(config.probes.wan_targets)

        matrix: dict[str, Any] = {}
        for target in targets:
            output = self._run_command(
                ["ping", "-c", "5", "-W", "2000", target],
                errors,
                f"ping matrix {target}",
            )
            matrix[target] = output
        return matrix

    def _dns_checks(self, config: WanMonitorConfig, errors: list[str]) -> dict[str, Any]:
        results: dict[str, Any] = {}
        for host in config.probes.dns_hosts:
            dig = self._run_command(["dig", host], errors, f"dig {host}")
            nslookup = self._run_command(["nslookup", host], errors, f"nslookup {host}")
            results[host] = {"dig": dig, "nslookup": nslookup}
        return results

    def _macos_network_logs(self, errors: list[str]) -> list[str] | None:
        output = self._run_command(
            [
                "log",
                "show",
                "--predicate",
                'eventMessage CONTAINS "network" OR eventMessage CONTAINS "DHCP" OR '
                'eventMessage CONTAINS "DNS"',
                "--last",
                "10m",
                "--style",
                "compact",
            ],
            errors,
            "macos network logs",
        )
        if not output:
            return None
        lines = [line for line in output.splitlines() if line.strip()]
        return lines[-100:]
