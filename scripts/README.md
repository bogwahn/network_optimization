# Scripts

Standalone executables. See [docs/project_structure.md](../docs/project_structure.md) for layout conventions.

## Shell (`.sh`)

| Script | Purpose |
| ------ | ------- |
| `pre-config-analysis.sh` | Snapshot current network state before router changes |
| `validate-network.sh` | Legacy multi-subnet validation retained for Phase 3 reference |
| `validate-phase1-network.sh` | Verify the CR200A single-LAN baseline, Internet/DNS, and NAS SMB reachability |
| `generate-inventory.sh` | Generate network inventory CSV |

First-time setup:

```bash
chmod +x scripts/*.sh
```

## Python (`.py`)

| Script | Purpose |
| ------ | ------- |
| `wan_monitor_ctl.py` | Install / uninstall / status for `com.user.wan-monitor` LaunchAgent |
| `generate-inventory-xlsx.py` | Create the filterable XLSX inventory view from the canonical CSV |

Generate the workbook after changing `data/Home.Network.Inventory.csv`:

```bash
python3 scripts/generate-inventory-xlsx.py
```

```bash
python3 scripts/wan_monitor_ctl.py install
python3 scripts/wan_monitor_ctl.py status
python3 scripts/wan_monitor_ctl.py uninstall
```

After `pip install -e .`:

```bash
wan-monitor-ctl install
```

## LaunchAgent plists

| File | Service |
| ---- | ------- |
| `com.user.wan-monitor.plist` | Background `wan_monitor` watch mode (installed by `wan_monitor_ctl.py`) |
