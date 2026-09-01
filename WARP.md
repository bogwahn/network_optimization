# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

Repository purpose

- Tracks a home network (routers, switches, NAS, workstations), documents topology and configuration, and provides shell scripts to analyze and validate a multi-subnet setup (CR200A → 192.168.1.0/24, Archer A6 gateway to 192.168.2.0/24).
- Includes Python tooling under `src/network_optimization/` — notably **wan_monitor** for Spectrum WAN diagnostics.

Documentation map

- docs/project_structure.md → canonical layout; update when moving/adding files
- docs/wan_monitor.md → WAN monitor usage
- scripts/README.md → script index (shell vs Python)

Common commands

- Install Python package (editable):
  - pip install -e .
  - pip install -e ".[dev]"   # includes pytest
- Make shell scripts executable (first time only):
  - chmod +x scripts/*.sh
- Pre-configuration analysis (documents current network state):
  - ./scripts/pre-config-analysis.sh
- Post-configuration validation (verifies multi-subnet routing, DHCP range, DNS):
  - ./scripts/validate-network.sh
- WAN monitor (after pip install -e .):
  - wan-monitor --mode once --stdout
  - wan-monitor --mode watch --stdout
  - wan-monitor --mode incident --led ont_los gateway_internet --stdout
  - wan-monitor --mode report
  - wan-monitor-ctl install
  - wan-monitor-ctl status
- WAN monitor (without install):
  - PYTHONPATH=src python3 -m network_optimization.wan_monitor --mode once --stdout
  - python3 scripts/wan_monitor_ctl.py install
- Python unit tests:
  - PYTHONPATH=src python3 -m unittest tests.wan_monitor.test_wan_monitor -v
- Lint shell scripts (optional):
  - shellcheck scripts/*.sh

Notes

- Python package: `network_optimization` in `src/`; prefer `pip install -e .` over raw PYTHONPATH.
- Config: `config/wan_monitor.yaml` (or `.json` if PyYAML unavailable).
- Logs: `~/Library/Logs/WanMonitor/` (events, incidents, reports).
- File naming: Python control logic in `src/.../ctl.py`; thin wrappers in `scripts/*.py`; bash only in `scripts/*.sh`.
- macOS specifics:
  - Scripts assume interface en0 and use ifconfig, netstat, arp, curl, nslookup.
  - validate-network.sh uses timeout for TCP port checks; on macOS you may need coreutils (brew install coreutils) and use gtimeout if timeout is unavailable.

Architecture and workflow (big picture)

- Multi-subnet workflow:

  1) Analyze current network: ./scripts/pre-config-analysis.sh
  2) Configure CR200A per docs/cr200a-config-guide.md (and docs/CR200A-MultiSubnet-Setup.md)
  3) Validate end-to-end: ./scripts/validate-network.sh

- WAN diagnostics workflow:

  1) Verify config/wan_monitor.yaml (ONT/gateway URLs, LAN IP)
  2) wan-monitor --mode watch or wan-monitor-ctl install
  3) wan-monitor --mode incident --led ont_los gateway_internet when LEDs go red
  4) wan-monitor --mode report for Spectrum escalation

- Key paths:
  - src/network_optimization/wan_monitor/ → probe loop, diagnostics, classification, ctl.py
  - config/wan_monitor.yaml → runtime settings
  - scripts/com.user.wan-monitor.plist → LaunchAgent template
  - scripts/wan_monitor_ctl.py → optional wrapper (logic lives in ctl.py)

Operational guidance

- When changing file names or layout, update docs/project_structure.md, README.md, WARP.md, and any tool-specific doc (grep for old paths).
- Prefer smallest useful command first when debugging (ping, netstat) before full validation scripts.
- During WAN outages, check wan_monitor logs before treating NAS mount failures as storage issues.
