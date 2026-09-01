"""Best-effort scrapers for ONT and gateway admin pages."""

from __future__ import annotations

import re
import urllib.error
import urllib.request
from typing import Any


def _fetch_url(url: str, timeout: int = 5) -> tuple[str | None, str | None]:
    try:
        request = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read(65536).decode("utf-8", errors="replace")
            return body, None
    except Exception as exc:
        return None, str(exc)


def _extract_patterns(body: str, patterns: dict[str, str]) -> dict[str, Any]:
    found: dict[str, Any] = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, body, re.IGNORECASE)
        if match:
            found[key] = match.group(1).strip()
    return found


def scrape_ont_admin(url: str) -> dict[str, Any]:
    """Scrape ONT admin page for LOS/alarm/optical hints."""
    body, error = _fetch_url(url)
    result: dict[str, Any] = {"url": url, "reachable": body is not None}
    if error:
        result["error"] = error
        return result

    assert body is not None
    patterns = {
        "los_state": r"LOS[^A-Za-z0-9]{0,10}(Up|Down|Off|On|Red|Green|Alarm|OK|Fail)",
        "alarm_state": r"Alarm[^A-Za-z0-9]{0,10}(Up|Down|Off|On|Red|Green|Active|Clear)",
        "optical_rx_dbm": r"(?:Rx|Receive|Optical)[^0-9\-]{0,20}(-?\d+\.?\d*)\s*dBm",
        "uptime": r"Up\s*Time[^0-9]{0,20}(\d[\d:dhms ]+)",
    }
    result.update(_extract_patterns(body, patterns))
    result["los_detected_in_html"] = "los" in body.lower() and "alarm" in body.lower()
    return result


def scrape_gateway_admin(url: str) -> dict[str, Any]:
    """Scrape Spectrum gateway admin page for WAN/online status."""
    body, error = _fetch_url(url)
    result: dict[str, Any] = {"url": url, "reachable": body is not None}
    if error:
        result["error"] = error
        return result

    assert body is not None
    patterns = {
        "online_state": r"Online[^A-Za-z0-9]{0,10}(Up|Down|Off|On|Connected|Disconnected|Red|Green)",
        "internet_state": r"Internet[^A-Za-z0-9]{0,10}(Up|Down|Off|On|Connected|Disconnected|Red|Green)",
        "wan_ip": r"WAN\s*IP[^0-9]{0,20}(\d+\.\d+\.\d+\.\d+)",
        "uptime": r"Up\s*Time[^0-9]{0,20}(\d[\d:dhms ]+)",
    }
    result.update(_extract_patterns(body, patterns))
    return result
