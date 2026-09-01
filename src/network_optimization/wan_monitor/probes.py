"""Probe implementations for WAN monitoring."""

from __future__ import annotations

import subprocess
import urllib.error
import urllib.request
from abc import ABC, abstractmethod

from .domain import ProbeLayerResult


class BaseLayerProbe(ABC):
    """Base class for layer probes."""

    @property
    @abstractmethod
    def layer(self) -> str:
        pass

    @abstractmethod
    def run(self, target: str) -> ProbeLayerResult:
        pass


class PingProbe(BaseLayerProbe):
    """Ping-based connectivity probe."""

    def __init__(self, layer: str, timeout: int = 3, count: int = 2):
        self._layer = layer
        self.timeout = timeout
        self.count = count

    @property
    def layer(self) -> str:
        return self._layer

    def run(self, target: str) -> ProbeLayerResult:
        try:
            result = subprocess.run(
                ["ping", "-c", str(self.count), "-W", str(self.timeout * 1000), target],
                capture_output=True,
                text=True,
                timeout=self.timeout + 1,
            )
            success = result.returncode == 0
            details = {"stdout": result.stdout.strip(), "stderr": result.stderr.strip()}
            message = f"Ping to {target} {'successful' if success else 'failed'}"
            return ProbeLayerResult(layer=self.layer, target=target, success=success, message=message, details=details)
        except subprocess.TimeoutExpired:
            return ProbeLayerResult(
                layer=self.layer, target=target, success=False, message=f"Ping to {target} timed out"
            )
        except FileNotFoundError:
            return ProbeLayerResult(
                layer=self.layer, target=target, success=False, message="ping command not found"
            )


class DnsProbe(BaseLayerProbe):
    """DNS resolution probe using host lookup."""

    @property
    def layer(self) -> str:
        return "dns"

    def run(self, target: str) -> ProbeLayerResult:
        try:
            result = subprocess.run(
                ["dig", "+short", target],
                capture_output=True,
                text=True,
                timeout=5,
            )
            addresses = [line.strip() for line in result.stdout.splitlines() if line.strip()]
            success = result.returncode == 0 and bool(addresses)
            return ProbeLayerResult(
                layer=self.layer,
                target=target,
                success=success,
                message=f"DNS lookup for {target} {'resolved' if success else 'failed'}",
                details={"addresses": addresses, "stderr": result.stderr.strip()},
            )
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return self._fallback_nslookup(target)

    def _fallback_nslookup(self, target: str) -> ProbeLayerResult:
        try:
            result = subprocess.run(
                ["nslookup", target],
                capture_output=True,
                text=True,
                timeout=5,
            )
            success = result.returncode == 0 and "can't find" not in result.stdout.lower()
            return ProbeLayerResult(
                layer=self.layer,
                target=target,
                success=success,
                message=f"DNS lookup for {target} {'resolved' if success else 'failed'}",
                details={"stdout": result.stdout.strip()},
            )
        except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
            return ProbeLayerResult(
                layer=self.layer,
                target=target,
                success=False,
                message=f"DNS lookup unavailable: {exc}",
            )


class HttpProbe(BaseLayerProbe):
    """HTTP connectivity probe."""

    @property
    def layer(self) -> str:
        return "http"

    def run(self, target: str) -> ProbeLayerResult:
        import time

        started = time.time()
        try:
            request = urllib.request.Request(target, method="GET")
            with urllib.request.urlopen(request, timeout=5) as response:
                elapsed = time.time() - started
                success = 200 <= response.status < 400
                return ProbeLayerResult(
                    layer=self.layer,
                    target=target,
                    success=success,
                    message=f"HTTP {response.status} from {target}",
                    details={"status": response.status, "elapsed_seconds": round(elapsed, 3)},
                )
        except urllib.error.HTTPError as exc:
            elapsed = time.time() - started
            success = exc.code < 500
            return ProbeLayerResult(
                layer=self.layer,
                target=target,
                success=success,
                message=f"HTTP {exc.code} from {target}",
                details={"status": exc.code, "elapsed_seconds": round(elapsed, 3)},
            )
        except Exception as exc:
            return ProbeLayerResult(
                layer=self.layer,
                target=target,
                success=False,
                message=f"HTTP request to {target} failed: {exc}",
            )


def run_probe_suite(config_probes, topology) -> list[ProbeLayerResult]:
    """Run all configured probes and return layered results."""
    results: list[ProbeLayerResult] = []

    lan_probe = PingProbe("lan")
    for target in config_probes.lan_targets:
        results.append(lan_probe.run(target))

    if config_probes.nas_target:
        results.append(lan_probe.run(config_probes.nas_target))

    wan_probe = PingProbe("wan")
    for target in config_probes.wan_targets:
        results.append(wan_probe.run(target))

    dns_probe = DnsProbe()
    for host in config_probes.dns_hosts:
        results.append(dns_probe.run(host))

    http_probe = HttpProbe()
    for url in config_probes.http_urls:
        results.append(http_probe.run(url))

    return results


def evaluate_state(probe_results: list[ProbeLayerResult]) -> tuple["WanState", int, int]:
    """Derive WanState from probe results."""
    from .domain import WanState

    lan_ok = all(r.success for r in probe_results if r.layer == "lan")
    wan_results = [r for r in probe_results if r.layer == "wan"]
    dns_results = [r for r in probe_results if r.layer == "dns"]
    http_results = [r for r in probe_results if r.layer == "http"]

    wan_ok = bool(wan_results) and all(r.success for r in wan_results)
    dns_ok = bool(dns_results) and all(r.success for r in dns_results)
    http_ok = bool(http_results) and all(r.success for r in http_results)

    failures = sum(1 for r in probe_results if not r.success)

    if not lan_ok:
        return WanState.INCIDENT, failures, 0
    if not wan_ok and not dns_ok:
        return WanState.WAN_DOWN, failures, 0
    if failures > 0:
        return WanState.DEGRADED, failures, 0
    if not http_ok and wan_ok and dns_ok:
        return WanState.DEGRADED, failures, 0
    return WanState.HEALTHY, failures, 0
