# Network Optimization

This repository documents and tracks the home network, including routers, switches, smart hubs, NAS, and other devices. It also stores discovery outputs used to identify each device.

## Objectives

- To design, document and implment a network topology that represents the best practices to create an organized, efficient and, most of all, fast local network for all available resources and devices.
- Build a utility that traverses a local network’s connections, identifies every reachable device or machine, and produces reports with all pertinent data and an inferred topology of the local network.

## Goals

1. Identify network contents and topology starting from any entry point (IP address or hostname).
2. Generate outputs that directly or indirectly support a visual diagram of the network topology (e.g., CSV/JSON suitable for graphing tools).
3. Create agents that will independently monitor different items or aspects of the local network on demand.

## Monitoring

**WAN monitor** — automated Spectrum fiber diagnostics (layered connectivity probes, LED correlation, incident classification, Spectrum escalation reports). See **[docs/wan_monitor.md](docs/wan_monitor.md)**.

Quick start (from repo root):

```bash
pip install -e .
wan-monitor --mode once --stdout
wan-monitor-ctl install   # optional background service
```

Without install:

```bash
PYTHONPATH=src python3 -m network_optimization.wan_monitor --mode once --stdout
```

## Project structure

See **[docs/project_structure.md](docs/project_structure.md)** for the canonical directory tree, naming conventions, and how to keep docs in sync when the codebase changes.

| Folder | Purpose |
| ------ | ------- |
| `analysis/` | Topology sketches and exploratory notes |
| `config/` | Runtime YAML/JSON for Python tools |
| `docs/` | Tool guides and network documentation |
| `inventory/` | Generated discovery CSVs |
| `scripts/` | Shell utilities and script wrappers — [scripts/README.md](scripts/README.md) |
| `src/network_optimization/` | Python packages |
| `tests/` | Unit tests |

## Inventory outputs

Place generated discovery results (e.g., CSV) in `inventory/` with a clear timestamped filename, such as `inventory/network_inventory.csv` or `inventory/network_inventory_YYYY-MM-DD.csv`.

The maintained network inventory lives in `data/Home.Network.Inventory.csv`. It is the canonical source for the filterable `data/Home.Network.Inventory.xlsx` companion. After updating the CSV, regenerate the workbook:

```bash
python3 scripts/generate-inventory-xlsx.py
```
