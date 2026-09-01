# WAN Monitor — Spectrum Fiber Diagnostics

Automated monitoring for Spectrum fiber WAN connectivity. Correlates layered probes (LAN, WAN, DNS, HTTP) with user-reported ONT/gateway LED states, classifies root cause, and produces evidence bundles for Spectrum support.

Designed for: ONT LOS/Alarm + gateway Online/Internet red LEDs, mixed outages, and “red but still working” episodes.

See also: [project_structure.md](project_structure.md) for repository layout and naming conventions.

## Quick Start

Run all commands from the **repository root** (or set `PYTHONPATH=src`).

### 1. Configure baseline (one-time)

Edit [`config/wan_monitor.yaml`](../config/wan_monitor.yaml) and verify:

- ONT and gateway admin URLs (from device stickers)
- Gateway LAN IP (`192.168.1.1` by default)
- Probe targets (NAS at `192.168.1.174` optional for LAN correlation)

JSON config is also supported: [`config/wan_monitor.json`](../config/wan_monitor.json).

### 2. Run a single probe cycle

```bash
PYTHONPATH=src python3 -m network_optimization.wan_monitor --mode once --stdout
```

### 3. Start continuous monitoring (recommended during investigation)

```bash
PYTHONPATH=src python3 -m network_optimization.wan_monitor --mode watch --stdout
```

Or install as a background LaunchAgent:

```bash
wan-monitor-ctl install    # after: pip install -e .
# or
python3 scripts/wan_monitor_ctl.py install

wan-monitor-ctl status
```

### 4. Capture an incident when lights go red

```bash
PYTHONPATH=src python3 -m network_optimization.wan_monitor --mode incident \
  --led ont_los gateway_internet \
  --note "both red, streaming still works" \
  --stdout
```

### 5. Generate a Spectrum escalation report

After 3+ incidents (or any ONT LOS evidence):

```bash
PYTHONPATH=src python3 -m network_optimization.wan_monitor --mode report
```

Use `--force-report` to generate before the threshold is met.

## CLI Reference

```bash
python3 -m network_optimization.wan_monitor [OPTIONS]
```

| Option | Description |
| ------ | ----------- |
| `--mode once` | Single probe cycle, then exit |
| `--mode watch` | Continuous monitoring (default) |
| `--mode incident` | Deep diagnostics + classification (manual trigger) |
| `--mode report` | Build Spectrum markdown report from incident log |
| `--config PATH` | Override config file (YAML or JSON) |
| `--led ID [ID ...]` | Reported LED identifiers for incident mode |
| `--note TEXT` | Free-text note attached to incident |
| `--stdout` | Human-readable console output in addition to JSONL |
| `--min-incidents N` | Minimum incidents before report (default: 3) |
| `--force-report` | Generate report even if threshold not met |

Installed entry points (after `pip install -e .`):

```bash
wan-monitor --mode once --stdout
wan-monitor-ctl install
```

## What Each Mode Does

### Watch mode

Every `interval_seconds` (default 60):

1. Ping LAN targets (gateway, optional NAS)
2. Ping WAN targets (`1.1.1.1`, `8.8.8.8`)
3. DNS lookup (`google.com`)
4. HTTP check (`https://example.com`)

State transitions:

```text
HEALTHY → DEGRADED → WAN_DOWN / INCIDENT
```

On transition to `WAN_DOWN` or `INCIDENT`, deep diagnostics run automatically (respecting `incident_cooldown_seconds`).

### Incident mode

Collects an evidence bundle:

- Routing (`netstat -rn`) and interfaces (`ifconfig`, `networksetup`)
- Ping matrix (gateway, NAS, WAN targets)
- DNS (`dig`, `nslookup`)
- Best-effort ONT/gateway admin page scrape
- macOS network logs (last 10 minutes)

Then runs the classification decision tree (see below).

### Report mode

Writes `spectrum_incident_report_YYYYMMDD_HHMMSS.md` to the configured report directory with:

- Incident timeline and classifications
- ONT LOS frequency
- Suggested talking points for Spectrum support

## Classification Outcomes

| Classification | Typical evidence |
| -------------- | ---------------- |
| `fiber_plant` | LAN OK, WAN fail, ONT LOS reported or scraped |
| `ont_cpe` | ONT LOS + unstable ONT uptime |
| `gateway_wan` | WAN fail, no ONT LOS, gateway issue |
| `mesh_lan` | LAN fail or WAN OK with mesh/LAN symptoms |
| `led_false_positive` | All probes OK but user reports red LEDs |
| `new_install_defect` | Recurring ONT LOS on new fiber service |

## Log Locations

All logs under `~/Library/Logs/WanMonitor/`:

| File | Contents |
| ---- | -------- |
| `events.jsonl` | Every probe cycle (`type: cycle`) |
| `incidents.jsonl` | Full incident bundles + classification |
| `reports/` | Generated Spectrum markdown reports |
| `stdout.log` | LaunchAgent standard output |
| `stderr.log` | LaunchAgent errors |

Example: tail live cycles

```bash
tail -f ~/Library/Logs/WanMonitor/events.jsonl
```

## LaunchAgent Management

```bash
# Install (writes ~/Library/LaunchAgents/com.user.wan-monitor.plist)
wan-monitor-ctl install

# Check loaded job
wan-monitor-ctl status

# Remove
wan-monitor-ctl uninstall
```

Equivalent script path (thin wrapper):

```bash
python3 scripts/wan_monitor_ctl.py install
```

Custom config path on install:

```bash
wan-monitor-ctl install --config config/wan_monitor.yaml
```

## Configuration Reference

Key sections in `config/wan_monitor.yaml`:

```yaml
topology:
  service_type: fiber_ont
  ont:
    admin_url: "http://192.168.1.1"
  gateway:
    admin_url: "http://192.168.100.1"
    lan_ip: "192.168.1.1"

probes:
  lan_targets: ["192.168.1.1"]
  wan_targets: ["1.1.1.1", "8.8.8.8"]
  dns_hosts: ["google.com"]
  http_urls: ["https://example.com"]
  nas_target: "192.168.1.174"

watch:
  interval_seconds: 60
  incident_cooldown_seconds: 300
```

## Safety Rules

The monitor **never**:

- Reboots ONT or gateway automatically
- Factory-resets Spectrum CPE
- Reseats or disconnects fiber

Reboot CPE only manually, after logging an incident, so evidence is preserved.

## Optional: NAS Share Monitor Integration

`share_guard.py` exposes `should_skip_share_repair(log_file)` for use by the separate `filesystem_optimization` share monitor. When WAN is down, NAS remount attempts should be skipped — the outage is upstream, not a NAS failure.

## Running Tests

```bash
PYTHONPATH=src python3 -m unittest tests.wan_monitor.test_wan_monitor -v
```

With dev dependencies:

```bash
pip install -e ".[dev]"
pytest tests/wan_monitor/
```

## Requirements

- macOS (uses `ping`, `dig`, `netstat`, `ifconfig`, `log show`)
- Python 3.9+
- PyYAML (for YAML config; JSON config works without it)
- Wired Mac on LAN recommended for most reliable probes during outages

## Troubleshooting

### Config fails to load (YAML)

Install PyYAML or point `--config` at `config/wan_monitor.json`:

```bash
pip install pyyaml
# or
PYTHONPATH=src python3 -m network_optimization.wan_monitor --config config/wan_monitor.json --mode once --stdout
```

### LaunchAgent not running

```bash
wan-monitor-ctl status
cat ~/Library/Logs/WanMonitor/stderr.log
plutil -lint ~/Library/LaunchAgents/com.user.wan-monitor.plist
```

Verify `PYTHONPATH` in the plist points at this repo’s `src/` directory.

### All probes pass but Spectrum lights are red

Use incident mode with `--led` when it happens. Over time, logs will show `led_false_positive` vs real WAN failures and build evidence for a CPE or firmware issue.

## Package Layout

```text
src/network_optimization/wan_monitor/
  __main__.py          CLI entry (wan-monitor)
  ctl.py               LaunchAgent control (wan-monitor-ctl)
  controller.py        Watch loop and state machine
  probes.py            LAN/WAN/DNS/HTTP probes
  diagnostics.py       Incident evidence collection
  classifier.py        Root-cause decision tree
  report_generator.py  Spectrum markdown reports
  config_loader.py     YAML/JSON config
  scrapers.py          ONT/gateway admin scrape
  reporters.py         JSONL + stdout logging
  share_guard.py       Optional cross-repo WAN-down guard

scripts/
  wan_monitor_ctl.py   Wrapper calling ctl.main (optional path)
  com.user.wan-monitor.plist
```
