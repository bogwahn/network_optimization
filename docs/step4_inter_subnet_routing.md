# Step 4: Inter-Subnet Routing and Firewall Rules Configuration

## Overview
This step implements routing between the wired subnet (192.168.1.0/24) and wireless subnet (192.168.2.0/24), along with appropriate firewall rules for security and functionality.

## Network Architecture Recap
- **CR200A Router**: 192.168.1.1 (Wired subnet gateway)
- **Archer A6 Router**: 192.168.1.2 (Wireless subnet gateway)
- **Wired Subnet**: 192.168.1.0/24 
- **Wireless Subnet**: 192.168.2.0/24

## Configuration Tasks

### Part A: CR200A Router Configuration (192.168.1.1)

#### 1. Add Static Route for Wireless Subnet
**Navigation**: Network → Routing → Static Routes (or Advanced → Static Routes)

**Route Configuration**:
- **Destination Network**: 192.168.2.0
- **Subnet Mask**: 255.255.255.0 (/24)
- **Gateway/Next Hop**: 192.168.1.2 (Archer A6)
- **Interface**: LAN
- **Metric**: 1
- **Description**: "Route to wireless subnet via Archer A6"

**Command equivalent** (if CLI access available):
```bash
# Add static route for wireless subnet
ip route add 192.168.2.0/24 via 192.168.1.2 dev br0
```

#### 2. Verify IP Forwarding is Enabled
**Navigation**: Advanced → System → IP Settings
- **Enable IP Forwarding**: ✅ Checked
- **Enable Inter-VLAN Routing**: ✅ Checked (if available)

### Part B: Archer A6 Router Configuration (192.168.1.2)

#### 1. Configure Firewall Rules
**Navigation**: Advanced → Security → Firewall → Access Control

##### Rule 1: Allow Wireless to Internet
- **Rule Name**: "Wireless-to-Internet"
- **Action**: Allow
- **Source**: 192.168.2.0/24
- **Destination**: 0.0.0.0/0 (Any/Internet)
- **Protocol**: All
- **Ports**: All
- **Schedule**: Always
- **Status**: Enable

##### Rule 2: Block SMB from Wireless to Wired
- **Rule Name**: "Block-SMB-Wireless-to-Wired"
- **Action**: Deny/Block
- **Source**: 192.168.2.0/24
- **Destination**: 192.168.1.0/24
- **Protocol**: TCP/UDP
- **Ports**: 445, 139, 137, 138 (SMB/NetBIOS)
- **Schedule**: Always
- **Status**: Enable

##### Rule 3: Allow HTTP/HTTPS from Wireless to Wired
- **Rule Name**: "Allow-HTTP-HTTPS-Wireless-to-Wired"
- **Action**: Allow
- **Source**: 192.168.2.0/24
- **Destination**: 192.168.1.0/24
- **Protocol**: TCP
- **Ports**: 80, 443
- **Schedule**: Always
- **Status**: Enable

##### Rule 4: Allow SSH from Wireless to Wired
- **Rule Name**: "Allow-SSH-Wireless-to-Wired"
- **Action**: Allow
- **Source**: 192.168.2.0/24
- **Destination**: 192.168.1.0/24
- **Protocol**: TCP
- **Port**: 22
- **Schedule**: Always
- **Status**: Enable

##### Rule 5: Allow Established Connections Back
- **Rule Name**: "Allow-Established-Wired-to-Wireless"
- **Action**: Allow
- **Source**: 192.168.1.0/24
- **Destination**: 192.168.2.0/24
- **Protocol**: All
- **Connection State**: Established, Related
- **Schedule**: Always
- **Status**: Enable

#### 2. Configure NAT Masquerading
**Navigation**: Advanced → Network → NAT Forwarding

**NAT Configuration**:
- **Enable NAT**: ✅ Checked
- **Masquerade/Source NAT**: ✅ Enable for 192.168.2.0/24
- **WAN Interface**: Use WAN port (connected to 192.168.1.2)
- **LAN Interface**: Use LAN/Wireless interfaces for 192.168.2.0/24

**Advanced NAT Rules** (if available):
- **Rule**: Masquerade 192.168.2.0/24 → 192.168.1.2
- **Description**: "NAT masquerading for wireless clients"

#### 3. Configure Routing on Archer A6
**Navigation**: Advanced → Network → Routing

##### Default Route to CR200A
- **Destination**: 0.0.0.0/0 (Default)
- **Gateway**: 192.168.1.1 (CR200A)
- **Interface**: WAN
- **Metric**: 1

##### Route for Wired Subnet
- **Destination**: 192.168.1.0/24
- **Gateway**: 192.168.1.1
- **Interface**: WAN
- **Metric**: 1

## Testing and Validation

### Part C: Connectivity Testing

#### 1. Test from Wired Subnet (192.168.1.x)
From a device on the wired network (e.g., LaHaciendaM1 at 192.168.1.21):

```bash
# Test ping to wireless subnet gateway
ping -c 4 192.168.2.1

# Test ping to a wireless device (example)
ping -c 4 192.168.2.100

# Test traceroute to see routing path
traceroute 192.168.2.1
```

#### 2. Test from Wireless Subnet (192.168.2.x)
From a wireless device connected to Archer A6:

```bash
# Test ping to wired subnet gateway
ping -c 4 192.168.1.1

# Test ping to wired devices
ping -c 4 192.168.1.21  # LaHaciendaM1
ping -c 4 192.168.1.174 # LaHaciendaNAS

# Test internet connectivity
ping -c 4 8.8.8.8
nslookup google.com
```

#### 3. Test Firewall Rules
From wireless device:

```bash
# Should work - HTTP access
curl -I http://192.168.1.21

# Should work - HTTPS access  
curl -I https://192.168.1.21

# Should work - SSH connection
ssh user@192.168.1.21

# Should be blocked - SMB access
telnet 192.168.1.174 445
# Expected: Connection refused or timeout
```

### Part D: Validation Scripts

The validation script `validate_step4_routing.sh` has been created and made executable. This script will:

- Auto-detect which subnet you're testing from (192.168.1.x or 192.168.2.x)
- Test basic connectivity to gateways and target subnets
- Validate firewall rules (when run from wireless subnet)
- Check NAT masquerading functionality
- Provide detailed results with pass/fail status

**Usage:**
```bash
# Make executable (already done)
chmod +x validate_step4_routing.sh

# Run from any device on either subnet
./validate_step4_routing.sh
```

## Implementation Summary

### Files Created for Step 4:
1. **step4_inter_subnet_routing.md** - Detailed configuration guide
2. **validate_step4_routing.sh** - Automated testing script  
3. **step4_configuration_checklist.md** - Implementation checklist

### Key Configuration Points:

**CR200A Router (192.168.1.1)**:
- Static route: 192.168.2.0/24 via 192.168.1.2
- IP forwarding enabled

**Archer A6 Router (192.168.1.2)**:
- Firewall rules for wireless → wired access control
- NAT masquerading for 192.168.2.0/24 subnet
- Routing configuration for inter-subnet communication

### Security Implementation:
- ✅ Internet access allowed from wireless subnet
- ✅ SMB ports (445, 139, 137, 138) blocked wireless → wired
- ✅ HTTP/HTTPS (80, 443) allowed wireless → wired
- ✅ SSH (22) allowed wireless → wired
- ✅ Established connections allowed wired → wireless
- ✅ NAT masquerading configured for wireless clients

### Testing Strategy:
- Automated validation script tests all connectivity
- Manual testing procedures documented
- Troubleshooting guide for common issues
- Completion criteria clearly defined

