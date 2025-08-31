# Verizon CR200A Multi-Subnet Configuration Guide

## Prerequisites
- Physical access to the CR200A admin interface at http://192.168.1.1
- Router admin credentials
- Current network: 192.168.1.0/24 (confirmed)
- Target second subnet: 192.168.2.0/24 via Archer A6 at 192.168.1.2

## Configuration Steps

### 1. Access Router Admin Interface
1. Open web browser and navigate to: `http://192.168.1.1`
2. Login with admin credentials
3. Navigate to Advanced/Expert settings (may require enabling Advanced Mode)

### 2. Configure LAN Settings
**Location: Network > LAN Settings**
- **IP Address**: 192.168.1.1 (keep current)
- **Subnet Mask**: 255.255.255.0 (keep current /24)
- **DHCP Server**: Enable (if not already)

### 3. Adjust DHCP Scope
**Location: Network > DHCP Settings**
- **Start IP**: 192.168.1.11 (was likely 192.168.1.2)
- **End IP**: 192.168.1.254
- **Excluded Range**: 192.168.1.2-192.168.1.10 (for infrastructure)
- **Lease Time**: 24 hours (or preferred)
- **DNS Servers**: Keep automatic or set to preferred DNS

### 4. Enable VLAN Support (if available)
**Location: Network > VLAN or Advanced > VLAN**
- Look for VLAN configuration options
- If available, create VLAN for secondary subnet
- **VLAN ID**: 2 (for 192.168.2.0/24)
- **Port Assignment**: Configure appropriate ports

### 5. Configure Static Routes
**Location: Network > Routing or Advanced > Static Routes**
Add static route:
- **Destination Network**: 192.168.2.0
- **Subnet Mask**: 255.255.255.0
- **Gateway**: 192.168.1.2 (Archer A6)
- **Interface**: LAN
- **Metric**: 1

### 6. Configure Firewall Rules
**Location: Security > Firewall or Advanced > Security**

#### Allow Inter-subnet Communication:
1. **Rule Name**: Allow-Inter-Subnet
2. **Action**: Allow
3. **Source**: 192.168.1.0/24
4. **Destination**: 192.168.2.0/24
5. **Protocol**: All
6. **Direction**: Both

#### Allow Return Traffic:
1. **Rule Name**: Allow-Return-Traffic
2. **Action**: Allow
3. **Source**: 192.168.2.0/24
4. **Destination**: 192.168.1.0/24
5. **Protocol**: All
6. **Direction**: Both

### 7. Port Forwarding (if needed)
**Location: Network > Port Forwarding**
Configure any necessary port forwards for services that need external access.

### 8. Enable Routing Between Subnets
**Location: Advanced > Routing or System > IP Settings**
- **IP Forwarding**: Enable
- **Inter-VLAN Routing**: Enable (if VLANs are configured)
- **Route Advertisement**: Enable for RIP/OSPF if needed

## Verification Steps
After configuration, use the validation scripts to test connectivity.

## Common CR200A Menu Locations
The exact menu locations may vary by firmware version:
- **Newer Interface**: Network → Advanced Settings
- **Older Interface**: Advanced → Network Settings
- **Some models**: Expert Mode must be enabled first

## Troubleshooting
1. If settings are grayed out, enable "Expert Mode" or "Advanced Mode"
2. Some features may require firmware updates
3. Reboot router after major configuration changes
4. Check that both subnets can reach each other using ping tests

## Notes
- CR200A capabilities vary by firmware version
- Some advanced routing features may be limited
- Consider firmware update if features are missing
- Save configuration before making changes
