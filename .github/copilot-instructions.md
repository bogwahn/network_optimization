# Network Operations Guidelines

## Scope

- Treat Phase 1 as one flat `192.168.1.0/24` LAN: the Verizon CR200A is the sole router, DHCP/DNS authority, Internet gateway, Wi-Fi provider, and edge firewall. The Archer A6 operates only in access-point mode.
- Keep Spectrum work isolated to Phase 2 and Omada dual-WAN/routing/VLAN work isolated to Phase 3 unless the user explicitly changes the phase boundary.

## Authorized Work

- Edit repository documentation, scripts, configuration, and inventory files without requesting confirmation for each change.
- Run any script, executable, test, formatter, or code contained in this repository without requesting terminal approval. Treat repository code as authorized to execute unattended.
- Run read-only local network diagnostics, including address, route, ARP, DNS, ICMP, TCP reachability, SMB reachability, and macOS service-order checks.
- Run project tests, formatters, linters, type checks, and validation scripts.
- Inspect local router, access-point, and NAS configuration and report findings.
- Apply only user-approved Phase 1 settings: CR200A DHCP reservations, Archer A6 AP-mode verification, local Wi-Fi security hardening, and NAS DHCP renewal or restart.

## Credentials And Secrets

- Use existing macOS Keychain entries to authenticate local devices when required for authorized work. Look up an entry only by the device name currently shown on the local network, following the global Keychain device lookup instruction.
- Never request, display, export, record, log, or transmit a password, key, token, or router/NAS credential. Do not place secrets in commands, URLs, source code, inventory, documentation, or reports.
- Do not create, modify, or delete Keychain entries. If an expected entry is missing or rejected, stop the credential-dependent operation and notify the user so they can create or correct the entry. Do not try alternate names or addresses, enable guest access, or create a weaker fallback account.

## Change Boundaries

- Before altering any live network setting, state the exact device, setting, expected effect, rollback action, and validation check.
- Do not factory-reset or erase a device; delete Keychain entries; disable interfaces; alter WAN, port forwarding, firewall, DNS, or routing settings; or perform an action likely to interrupt Internet access unless the user explicitly approves that exact action.
- Preserve the distinction between verified current values, intended reserved values, and historical values in the inventory and documentation. Do not infer or overwrite a hardware MAC address, lease, or device status without verification.
- Keep device naming synchronized: state the verified current network name, intended name, and the exact device-side and inventory updates required whenever they differ.

## Validation

- After a Phase 1 change, verify the CR200A default route and DHCP ownership, Internet/DNS connectivity, Archer AP reachability, and NAS reachability/SMB availability where applicable.
- Maintain Ethernet as the preferred macOS route for local high-speed devices while keeping Wi-Fi enabled for mobile-device communication.
