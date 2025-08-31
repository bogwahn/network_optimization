# CR200A Multi-Subnet Configuration Package

## Overview
This package provides everything needed to configure your Verizon CR200A router for multi-subnet support, enabling communication between:
- **Primary subnet**: 192.168.1.0/24 (CR200A)
- **Secondary subnet**: 192.168.2.0/24 (via Archer A6 at 192.168.1.2)

## Current Network Status
✅ **CR200A Router**: 192.168.1.1 - Accessible via HTTP  
✅ **Archer A6 Router**: 192.168.1.2 - Accessible and ready  
✅ **Internet Connectivity**: Working  
✅ **DNS Resolution**: Working  
❌ **Secondary Subnet**: 192.168.2.0/24 not yet accessible (expected)

## Files Included

### 1. `pre-config-analysis.sh`
**Purpose**: Analyze current network before making changes  
**Usage**: `./pre-config-analysis.sh`  
**What it does**: Scans network, tests connectivity, analyzes IP distribution

### 2. `cr200a-config-guide.md`  
**Purpose**: Step-by-step manual configuration guide for CR200A  
**Contents**: Detailed instructions for accessing and configuring the router web interface

### 3. `validate-network.sh`
**Purpose**: Test network connectivity after configuration  
**Usage**: `./validate-network.sh`  
**What it does**: Validates multi-subnet routing, DHCP ranges, and connectivity

## Configuration Workflow

### Step 1: Pre-Configuration Analysis
```bash
./pre-config-analysis.sh
```
Run this to document current state and confirm readiness.

### Step 2: Configure CR200A Router
Follow the detailed guide in `cr200a-config-guide.md`:

1. **Access Router**: Navigate to http://192.168.1.1
2. **Adjust DHCP**: Change range to 192.168.1.11-254
3. **Add Static Route**: 192.168.2.0/24 via 192.168.1.2
4. **Configure Firewall**: Allow inter-subnet communication
5. **Enable Routing**: Turn on IP forwarding

### Step 3: Validate Configuration
```bash
./validate-network.sh
```
Run this after configuration to verify everything works.

## Key Configuration Details

### DHCP Configuration
- **Start IP**: 192.168.1.11
- **End IP**: 192.168.1.254  
- **Reserved Range**: 192.168.1.2-192.168.1.10 (for infrastructure)

### Static Route
- **Destination**: 192.168.2.0
- **Netmask**: 255.255.255.0
- **Gateway**: 192.168.1.2 (Archer A6)
- **Interface**: LAN

### Firewall Rules
1. **Allow 192.168.1.x → 192.168.2.x**
2. **Allow 192.168.2.x → 192.168.1.x**
3. **Maintain existing internet access rules**

## Current Network Analysis Results

### Device Distribution
- **Infrastructure (≤.10)**: 192.168.1.1, 192.168.1.2
- **DHCP Range (.11-.100)**: 192.168.1.11, 192.168.1.21, 192.168.1.22
- **Extended (>.100)**: Multiple devices in 158-178 range

### Key Observations
1. Current DHCP seems to start around .11 (good!)
2. Many devices in high IP range (may need DHCP adjustment)
3. Archer A6 at 192.168.1.2 is properly positioned for gateway role
4. Internet and DNS working normally

## Troubleshooting Notes

### If Configuration Options Are Missing:
- Enable "Advanced Mode" or "Expert Mode" in router interface
- Check for firmware updates
- Some features may be limited by router capabilities

### If Multi-Subnet Routing Doesn't Work:
1. Verify static route is properly configured
2. Check firewall rules allow inter-subnet traffic
3. Confirm Archer A6 is configured for 192.168.2.0/24 subnet
4. Test with ping from both subnets

### Common Issues:
- **Grayed out options**: Enable advanced/expert mode
- **Route not working**: Check gateway IP (192.168.1.2) is accessible
- **Partial connectivity**: Verify firewall rules in both directions

## Testing Checklist

After configuration, verify:
- [ ] Can ping 192.168.1.1 from both subnets
- [ ] Can ping 192.168.2.1 from 192.168.1.x devices  
- [ ] Devices on both subnets can reach internet
- [ ] DHCP assigns IPs in 192.168.1.11-254 range
- [ ] Static route appears in routing table
- [ ] Inter-subnet file sharing works (if needed)

## Next Steps After CR200A Configuration

1. **Configure Archer A6** for 192.168.2.0/24 subnet
2. **Test connectivity** between subnets
3. **Configure services** that need to span subnets
4. **Update firewall rules** for specific services if needed

---

**Note**: This configuration maintains the simplest working solution approach. Additional complexity should only be added after basic functionality is confirmed working.
