# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

Repository purpose
- Tracks a home network (routers, switches, NAS, workstations), documents topology and configuration, and provides shell scripts to analyze and validate a multi-subnet setup (CR200A → 192.168.1.0/24, Archer A6 gateway to 192.168.2.0/24).

Common commands
- Make scripts executable (first time only):
  - chmod +x scripts/*.sh
- Pre-configuration analysis (documents current network state):
  - ./scripts/pre-config-analysis.sh
- Post-configuration validation (verifies multi-subnet routing, DHCP range, DNS):
  - ./scripts/validate-network.sh
- Lint shell scripts (optional but recommended):
  - brew install shellcheck
  - shellcheck scripts/*.sh
- Format shell scripts (optional):
  - brew install shfmt
  - shfmt -w scripts
- Targeted checks (useful when debugging one thing without running the full script):
  - ping -c 1 192.168.2.1                 # verify secondary subnet gateway reachable
  - netstat -rn | grep "192.168.2"        # check route existence
  - nslookup google.com                    # verify DNS resolution

Notes
- No build system or unit test framework is present in this repository; verification is done via the provided shell scripts and ad-hoc checks above.
- Cross-platform: the scripts run on both macOS and Linux. They auto-detect the primary interface (the one carrying the default route) instead of hardcoding en0, and use a portable ping timeout (macOS `ping -W` is milliseconds, Linux `ping -W` is seconds), so probes to unreachable hosts fail fast instead of hanging.
- Cloud Agent environment: `.cursor/environment.json` provisions the toolchain (shellcheck, shfmt, iproute2, net-tools, iputils-ping, dnsutils, curl, coreutils) and marks the scripts executable. Note that a sandboxed VM has no home LAN, so pre-config/validate scripts will report the 192.168.x hosts as unreachable — that is expected outside the real network.
- macOS specifics:
  - Scripts use ifconfig, netstat, arp, curl, nslookup (all standard on macOS).
  - validate-network.sh uses timeout for TCP port checks; on macOS you may need coreutils (brew install coreutils) and use gtimeout if timeout is unavailable.
- Editing preference: Use Cursor for editing files and comparing diffs.

Architecture and workflow (big picture)
- Workflow:
  1) Analyze current network: ./scripts/pre-config-analysis.sh
  2) Configure CR200A per docs/cr200a-config-guide.md (and docs/CR200A-MultiSubnet-Setup.md)
  3) Validate end-to-end: ./scripts/validate-network.sh
- Directories and responsibilities:
  - scripts/: Self-contained bash utilities.
    - pre-config-analysis.sh → snapshots current state (IP, gateway, ARP, DHCP-range heuristic, DNS/internet reachability) and basic reachability to 192.168.1.1/.2 and 192.168.2.1.
    - validate-network.sh → post-change assertions (gateway reachability, inter-subnet pings, routing table inspection, DNS checks, simple TCP port probes to 192.168.1.1).
  - docs/: Living documentation for configuration and context.
    - CR200A-MultiSubnet-Setup.md → end-to-end kit with workflow and expectations.
    - cr200a-config-guide.md → step-by-step CR200A UI changes (DHCP scope, static route to 192.168.2.0/24 via 192.168.1.2, firewall rules, optional VLANs).
    - network_documentation.md → captured current-state inventory, observations, and pending tasks.
    - static_ip_requirements.md → DHCP reservation strategy and priorities.
  - analysis/: Notes and topology sketches (e.g., analysis/network_topology.txt) used to derive the target design.
  - inventory/: Place discovery results here (e.g., network_inventory_YYYY-MM-DD.csv) as mentioned in README.
  - reports/: Intended for compiled summaries/exports if produced.
- Assumptions encoded across scripts/docs:
  - Primary subnet: 192.168.1.0/24, gateway 192.168.1.1 (CR200A), DHCP scope starting at .11.
  - Secondary subnet: 192.168.2.0/24 via 192.168.1.2 (Archer A6), static route on CR200A to 192.168.2.0/24 via 192.168.1.2, inter-subnet firewall allow rules in both directions.

Operational guidance
- When running validations, prefer the smallest useful command first (e.g., ping specific hosts, inspect routes) before broader sweeps. This keeps the troubleshooting loop fast and focused.
- Keep inventory CSVs in inventory/ with clear timestamps; update docs/network_documentation.md after major changes.

