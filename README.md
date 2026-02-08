# Network Optimization

This repository documents and tracks the home network, including routers, switches, smart hubs, NAS, and other devices. It also stores discovery outputs used to identify each device.

## Objective
- Build a utility that traverses a local network’s connections, identifies every reachable device or machine, and produces reports with all pertinent data and an inferred topology of the local network.

## Goals
1. Identify network contents and topology starting from any entry point (IP address or hostname).
2. Generate outputs that directly or indirectly support a visual diagram of the network topology (e.g., CSV/JSON suitable for graphing tools).
3. Create agents that will independently monitor different items or aspects of the local network on demand.
4. 

Project structure (key folders):
- analysis/ — exploratory notes, mapping, and network topology sketches
- docs/ — device documentation and configuration notes per device
- inventory/ — generated reports (e.g., network inventory CSVs)
- scripts/ — helper scripts for discovery and reporting
- reports/ — compiled summaries/exports for sharing

Inventory outputs:
- Place generated discovery results (e.g., CSV) in inventory/ with a clear timestamped filename, such as inventory/network_inventory.csv or inventory/network_inventory_YYYY-MM-DD.csv.

Editing preference:

