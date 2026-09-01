# Phase 1 Network Baseline

## Scope

Phase 1 is a single `192.168.1.0/24` LAN. The Verizon CR200A is the sole Internet gateway, DHCP server, DNS authority, Wi-Fi provider, and edge firewall. The TP-Link Archer A6 is an access point only. Spectrum is isolated until Phase 2; Omada dual-WAN, VLAN, and routing work is deferred to Phase 3.

## Progress

- [x] Define the Phase 1 single-LAN architecture and service ownership.
- [x] Normalize the canonical CSV inventory and generate its XLSX view.
- [x] Add a Phase 1 validation script and confirm CR200A, Archer, Asustor SMB, Internet, and DNS reachability.
- [x] Record the CR200A, Archer, Asustor, and Synology evidence available so far.
- [x] Configure the WAN monitor baseline for the Verizon CR200A topology.
- [ ] Verify the CR200A DHCP scope and existing reservations.
- [ ] Reserve `.2` for the Archer A6, `.40` for the Asustor, and `.42` for the Synology on the CR200A.
- [ ] Move the Asustor from its current `.174` lease to the `.40` reservation and validate SMB.
- [ ] Restore the Synology to an active CR200A DHCP lease, assign `.42`, and validate SMB.
- [ ] Verify Archer AP-mode configuration, shared Wi-Fi security, WPS disabled, and remote administration disabled.
- [ ] Record verified MacMini M4, iPad, Meta Quest 3, switch, and smart-home device details in the inventory.

## Verified State

| Component | Address | Evidence | State |
| --- | --- | --- | --- |
| Verizon CR200A | `192.168.1.1` | Default route, ICMP, internet, and DNS checks passed | Active |
| TP-Link Archer A6 | `192.168.1.2` | ICMP check passed; MAC `98:DA:C4:F2:B3:22` | Active AP management address |
| Asustor AS1102T-74F9 | `192.168.1.174` | ICMP and SMB TCP `445` checks passed; MAC `78:72:64:41:74:F9` | Active |
| Synology DiskStation DS223j | Previously `192.168.1.153` | Ethernet link LED active; CR200A lists stale/inactive lease; MAC `90:09:D0:93:3E:77` | Needs DHCP recovery |

The Asustor rejected guest SMB authentication. This confirms that SMB is reachable and correctly protected; connect with its existing Keychain-backed NAS account, not Guest.

## Address Plan

Use CR200A DHCP reservations for stable devices. Do not configure static addresses directly on client devices.

| Range | Purpose |
| --- | --- |
| `.2-.19` | Network infrastructure |
| `.20-.39` | Servers and workstations |
| `.40-.49` | NAS devices |
| `.50-.69` | Peripherals |
| `.70-.99` | General DHCP clients |
| `.100-.199` | Smart home and IoT devices |
| `.200+` | Unused |

Planned reservations are `.2` for the Archer A6, `.40` for the Asustor, and `.42` for the Synology. These are intended values, not evidence of a current lease. See [Home.Network.Inventory.csv](../data/Home.Network.Inventory.csv) for the full record and [Home.Network.Inventory.xlsx](../data/Home.Network.Inventory.xlsx) for a filterable view.

## NAS Recovery

1. Keep the Asustor at its proven current address, `192.168.1.174`, until its CR200A reservation is created and it renews DHCP.
2. Create an Asustor reservation for MAC `78:72:64:41:74:F9` at `.40`, then renew its DHCP lease or restart it. Confirm ping and SMB TCP `445` before updating mounts.
3. Restart the Synology normally. If it does not receive a current lease, use only its documented network-reset procedure, never a factory or data reset.
4. When the Synology becomes active, bind MAC `90:09:D0:93:3E:77` to `.42` and validate it with the Phase 1 script.
5. Mount NAS shares directly by IP from the MacMini M4. If a Keychain item is missing or rejected, stop and notify the user; do not enable Guest access or store credentials in this repository.

## Security Baseline

- Use WPA3-Personal where required clients support it; otherwise use WPA2/WPA3 transition mode.
- Use the same SSID and security configuration on the CR200A and Archer A6 for roaming.
- Disable WPS and remote administration. Restrict device administration to the local LAN.
- Maintain unique administrator passwords outside this repository and back up router/AP configurations after verified changes.
- Keep Ethernet first in macOS service order for high-speed local traffic while Wi-Fi remains enabled for mobile-device communication.

## Validation

Run from the repository root:

```bash
bash scripts/validate-phase1-network.sh
```

The script verifies the CR200A default route, CR200A and Archer reachability, Asustor reachability and SMB, internet, DNS, and local NAS MAC discovery. When the Synology receives a current address, include it explicitly:

```bash
SYNOLOGY_IP=192.168.1.42 bash scripts/validate-phase1-network.sh
```

Before any live network change, record the device, setting, expected effect, rollback action, and validation command. Afterward, rerun the Phase 1 validator.
