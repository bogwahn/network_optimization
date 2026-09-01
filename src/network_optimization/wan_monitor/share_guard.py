"""Optional integration guard for share_monitor during WAN outages."""

from __future__ import annotations

import json
from pathlib import Path

from .domain import WanState


def read_latest_state(log_file: str) -> WanState | None:
    """Read the most recent WAN state from the events log."""
    path = Path(log_file).expanduser()
    if not path.exists():
        return None

    latest: WanState | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if entry.get("type") != "cycle":
            continue
        state_value = entry.get("state")
        if state_value:
            try:
                latest = WanState(state_value)
            except ValueError:
                continue
    return latest


def should_skip_share_repair(log_file: str) -> bool:
    """Return True when share repair should be skipped due to WAN outage."""
    state = read_latest_state(log_file)
    return state in (WanState.WAN_DOWN, WanState.INCIDENT)
