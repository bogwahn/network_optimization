# Step 4 Configuration Checklist: Inter-Subnet Routing and Firewall Rules

## Pre-Configuration Checklist

### Prerequisites ✅
- [ ] CR200A Router accessible at 192.168.1.1
- [ ] Archer A6 Router accessible at 192.168.1.2
- [ ] Both routers have administrative access
- [ ] Current network documentation available
- [ ] Backup of existing router configurations completed

### Network Status Verification
- [ ] Wired subnet (192.168.1.0/24) operational
- [ ] Archer A6 configured for wireless subnet (192.168.2.0/24)
- [ ] Internet connectivity working on both routers

## Configuration Tasks

### Part A: CR200A Router (192.168.1.1) ✅

#### Static Route Configuration
- [ ] Navigate to: Network → Routing → Static Routes
- [ ] Add route for 192.168.2.0/24 via 192.168.1.2
- [ ] Verify route appears in routing table
- [ ] Save configuration

**Route Details:**
```
Destination: 192.168.2.0
Netmask: 255.255.255.0 (/24)
Gateway: 192.168.1.2
Interface: LAN
Metric: 1
```

#### IP Forwarding Verification
- [ ] Navigate to: Advanced → System → IP Settings  
- [ ] Confirm IP Forwarding is enabled
- [ ] Confirm Inter-VLAN Routing is enabled (if available)
- [ ] Save configuration

### Part B: Archer A6 Router (192.168.1.2) ✅

#### Firewall Rules Configuration
- [ ] Navigate to: Advanced → Security → Firewall

##### Rule 1: Allow Wireless to Internet
- [ ] Rule Name: "Wireless-to-Internet"
- [ ] Source: 192.168.2.0/24 → Destination: 0.0.0.0/0
- [ ] Action: Allow, Protocol: All, Status: Enable

##### Rule 2: Block SMB (Wireless → Wired)
- [ ] Rule Name: "Block-SMB-Wireless-to-Wired"
- [ ] Source: 192.168.2.0/24 → Destination: 192.168.1.0/24
- [ ] Ports: 445, 139, 137, 138, Action: Deny/Block

##### Rule 3: Allow HTTP/HTTPS (Wireless → Wired)
- [ ] Rule Name: "Allow-HTTP-HTTPS-Wireless-to-Wired"
- [ ] Source: 192.168.2.0/24 → Destination: 192.168.1.0/24
- [ ] Ports: 80, 443, Action: Allow

##### Rule 4: Allow SSH (Wireless → Wired)
- [ ] Rule Name: "Allow-SSH-Wireless-to-Wired"  
- [ ] Source: 192.168.2.0/24 → Destination: 192.168.1.0/24
- [ ] Port: 22, Action: Allow

##### Rule 5: Allow Established Connections (Wired → Wireless)
- [ ] Rule Name: "Allow-Established-Wired-to-Wireless"
- [ ] Source: 192.168.1.0/24 → Destination: 192.168.2.0/24
- [ ] Connection State: Established, Related, Action: Allow

#### NAT Masquerading Configuration
- [ ] Navigate to: Advanced → Network → NAT Forwarding
- [ ] Enable NAT for 192.168.2.0/24 subnet
- [ ] Configure source NAT/masquerading to 192.168.1.2
- [ ] Save configuration

#### Routing Configuration  
- [ ] Navigate to: Advanced → Network → Routing
- [ ] Verify default route to 192.168.1.1 (CR200A)
- [ ] Add route for 192.168.1.0/24 via 192.168.1.1 if needed
- [ ] Save configuration

## Testing and Validation

### Automated Testing
- [ ] Run validation script from wired subnet device
- [ ] Run validation script from wireless subnet device
- [ ] Review test results and fix any failures

**Commands:**
```bash
# From wired subnet (192.168.1.x)
./validate_step4_routing.sh

# From wireless subnet (192.168.2.x)  
./validate_step4_routing.sh
```

### Manual Testing Checklist

#### From Wired Subnet (192.168.1.x)
- [ ] Ping 192.168.2.1 (wireless gateway)
- [ ] Ping wireless device (e.g., 192.168.2.100)
- [ ] Traceroute shows correct path via 192.168.1.2
- [ ] Internet connectivity works (ping 8.8.8.8)

#### From Wireless Subnet (192.168.2.x)
- [ ] Ping 192.168.1.1 (wired gateway)
- [ ] Ping 192.168.1.21 (LaHaciendaM1)
- [ ] Ping 192.168.1.174 (LaHaciendaNAS)
- [ ] Internet connectivity works (ping 8.8.8.8)

#### Firewall Rule Testing (From Wireless)
**Should Work:**
- [ ] HTTP access: `curl -I http://192.168.1.21`
- [ ] HTTPS access: `curl -I https://192.168.1.21`
- [ ] SSH access: `ssh user@192.168.1.21`

**Should Be Blocked:**
- [ ] SMB port 445: `telnet 192.168.1.174 445` (expect timeout)
- [ ] NetBIOS port 139: `telnet 192.168.1.174 139` (expect timeout)

#### NAT and Internet Testing
- [ ] External HTTP requests work from wireless subnet
- [ ] DNS resolution works from wireless subnet
- [ ] External IP appears as router's IP (masqueraded)

## Troubleshooting Guide

### Common Issues and Solutions

#### Routing Not Working
- [ ] Verify static route exists in CR200A routing table
- [ ] Check gateway 192.168.1.2 is reachable from CR200A
- [ ] Confirm IP forwarding enabled on CR200A
- [ ] Verify Archer A6 is forwarding packets correctly

#### Firewall Rules Not Working
- [ ] Check rule order (allow/deny rules should be in correct order)
- [ ] Verify source/destination subnets are correct
- [ ] Confirm port numbers are accurate
- [ ] Check if rules are enabled and saved

#### NAT Issues
- [ ] Verify NAT/masquerading is enabled on Archer A6
- [ ] Check that wireless devices get 192.168.2.x addresses
- [ ] Confirm default route points to 192.168.1.1
- [ ] Test outbound connections from wireless devices

### Verification Commands

```bash
# Check routing table (CR200A equivalent)
ip route show
netstat -rn

# Test specific ports
nc -zv 192.168.1.174 445  # Test SMB (should fail from wireless)
nc -zv 192.168.1.21 22    # Test SSH (should work from wireless)

# Check NAT functionality  
curl http://httpbin.org/ip  # Should show router's external IP

# Trace packet path
traceroute 192.168.2.1  # From wired to wireless
traceroute 192.168.1.1  # From wireless to wired
```

## Completion Criteria

Step 4 is complete when:
- [ ] All validation script tests pass
- [ ] Inter-subnet ping works in both directions  
- [ ] Internet access works from both subnets
- [ ] SMB ports are properly blocked (wireless → wired)
- [ ] HTTP/HTTPS/SSH access works (wireless → wired)
- [ ] NAT masquerading functional for wireless clients
- [ ] Routing tables show correct entries

## Documentation Updates

After successful completion:
- [ ] Update network topology diagrams
- [ ] Document final firewall rule configurations
- [ ] Record any router-specific configuration notes
- [ ] Update testing procedures with actual results

---

**Note**: Following the simplest working solution principle - verify basic functionality before adding any additional complexity.
