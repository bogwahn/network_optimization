"""Spectrum escalation report generation."""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any


ONT_LOS_MARKERS = {"ont_los", "los", "alarm", "ont_alarm"}


def load_incidents(incident_log_file: str) -> list[dict[str, Any]]:
    path = Path(incident_log_file).expanduser()
    if not path.exists():
        return []

    incidents: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if entry.get("type") == "incident":
            incidents.append(entry)
    return incidents


def _has_ont_los(incident: dict[str, Any]) -> bool:
    led = incident.get("led_snapshot") or {}
    reported = {str(item).lower() for item in led.get("reported_leds", [])}
    if reported & ONT_LOS_MARKERS:
        return True
    ont_scrape = led.get("ont_scrape") or {}
    los_state = str(ont_scrape.get("los_state", "")).lower()
    alarm_state = str(ont_scrape.get("alarm_state", "")).lower()
    return any(token in los_state for token in ("down", "red", "alarm", "fail")) or any(
        token in alarm_state for token in ("active", "red", "alarm", "fail")
    )


def should_generate_report(incidents: list[dict[str, Any]], min_incidents: int = 3) -> bool:
    if len(incidents) >= min_incidents:
        return True
    return any(_has_ont_los(incident) for incident in incidents)


def generate_spectrum_report(
    incidents: list[dict[str, Any]],
    output_dir: str,
    service_note: str = "New Spectrum fiber service with intermittent ONT LOS/Alarm.",
) -> Path:
    report_dir = Path(output_dir).expanduser()
    report_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = report_dir / f"spectrum_incident_report_{timestamp}.md"

    classifications = Counter(
        (incident.get("classification") or {}).get("classification", "unknown") for incident in incidents
    )
    ont_los_count = sum(1 for incident in incidents if _has_ont_los(incident))

    lines = [
        "# Spectrum Incident Report",
        "",
        f"Generated: {datetime.now().isoformat()}",
        "",
        "## Summary",
        "",
        f"- Total incidents logged: **{len(incidents)}**",
        f"- Incidents with ONT LOS/Alarm evidence: **{ont_los_count}**",
        f"- Service context: {service_note}",
        "",
        "## Classification breakdown",
        "",
    ]

    for label, count in sorted(classifications.items()):
        lines.append(f"- `{label}`: {count}")

    lines.extend(["", "## Incident timeline", ""])
    for incident in incidents[-20:]:
        ts = datetime.fromtimestamp(float(incident.get("timestamp", 0))).isoformat()
        classification = (incident.get("classification") or {}).get("classification", "unknown")
        trigger = incident.get("trigger", "unknown")
        state = incident.get("state", "unknown")
        lines.append(f"- `{ts}` trigger=`{trigger}` state=`{state}` classification=`{classification}`")

        led = incident.get("led_snapshot") or {}
        reported = led.get("reported_leds") or []
        if reported:
            lines.append(f"  - reported LEDs: {', '.join(reported)}")
        note = led.get("note")
        if note:
            lines.append(f"  - note: {note}")

        ont_scrape = led.get("ont_scrape") or {}
        if ont_scrape.get("optical_rx_dbm"):
            lines.append(f"  - ONT optical Rx: {ont_scrape['optical_rx_dbm']} dBm")

    lines.extend(
        [
            "",
            "## Request for Spectrum support",
            "",
            "- Account is new fiber; intermittent ONT LOS/Alarm has been observed.",
            "- Gateway Online/Internet LEDs correlate with WAN probe failures during incidents.",
            "- Please verify ONT optical levels at the customer premise and inspect the entry-box connector.",
            "- Confirm provisioning and evaluate ONT/gateway swap if plant levels are in spec.",
            "",
        ]
    )

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path
