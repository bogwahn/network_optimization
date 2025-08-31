#!/bin/bash

# Pre-Configuration Network Analysis
# Analyzes current network setup before CR200A configuration

echo "=== Pre-Configuration Network Analysis ==="
echo "Date: $(date)"
echo ""

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_info() {
    echo -e "${YELLOW}INFO${NC}: $1"
}

print_result() {
    echo -e "${GREEN}RESULT${NC}: $1"
}

echo "1. Current Network Configuration"
echo "================================"

# Current IP and network info
CURRENT_IP=$(ifconfig en0 | grep "inet " | awk '{print $2}' | head -1)
print_result "Current IP: $CURRENT_IP"

CURRENT_MASK=$(ifconfig en0 | grep "inet " | awk '{print $4}' | head -1)
print_result "Current Netmask: $CURRENT_MASK"

# Gateway info
DEFAULT_GW=$(netstat -rn | grep "^default" | grep "en0" | awk '{print $2}' | head -1)
print_result "Default Gateway: $DEFAULT_GW"

echo ""
echo "2. Discovered Network Devices"
echo "============================="

# ARP table analysis
print_info "Scanning ARP table for active devices..."
arp -a | grep "192.168.1" | sort -V

echo ""
echo "3. Router Accessibility Test"
echo "============================"

# Test router access
print_info "Testing CR200A router access..."
if ping -c 1 -W 1000 192.168.1.1 > /dev/null 2>&1; then
    print_result "CR200A (192.168.1.1) is accessible"
    
    # Try to get router info via HTTP
    if curl -s --connect-timeout 5 "http://192.168.1.1" > /dev/null 2>&1; then
        print_result "HTTP access to CR200A web interface is working"
    else
        print_info "HTTP access test inconclusive (may require authentication)"
    fi
else
    print_result "CR200A (192.168.1.1) is not responding to ping"
fi

# Test Archer A6
print_info "Testing Archer A6 router access..."
if ping -c 1 -W 1000 192.168.1.2 > /dev/null 2>&1; then
    print_result "Device at 192.168.1.2 is accessible (likely Archer A6)"
else
    print_result "No device found at 192.168.1.2"
fi

echo ""
echo "4. Current DHCP Range Analysis"
echo "============================="

# Analyze current IP distribution
print_info "Current device IP distribution:"
arp -a | grep "192.168.1" | sed 's/.*(\([0-9.]*\)).*/\1/' | sort -V | while read ip; do
    octet=$(echo $ip | cut -d. -f4)
    if [ $octet -le 10 ]; then
        echo "  $ip - Infrastructure range (≤ .10)"
    elif [ $octet -ge 11 ] && [ $octet -le 100 ]; then
        echo "  $ip - Likely DHCP range (.11-.100)"
    else
        echo "  $ip - Extended range (>.100)"
    fi
done

echo ""
echo "5. Network Reachability Test"
echo "============================"

# Test if 192.168.2.x is already reachable
print_info "Testing if 192.168.2.x subnet is already accessible..."

# Quick ping sweep of 192.168.2.1
if ping -c 1 -W 1000 192.168.2.1 > /dev/null 2>&1; then
    print_result "192.168.2.1 is already reachable! Multi-subnet may already be configured"
else
    print_result "192.168.2.1 is not reachable (expected before configuration)"
fi

echo ""
echo "6. DNS and Internet Connectivity"
echo "================================="

# Test DNS
if nslookup google.com > /dev/null 2>&1; then
    print_result "DNS resolution is working"
else
    print_result "DNS resolution issues detected"
fi

# Test internet
if ping -c 1 8.8.8.8 > /dev/null 2>&1; then
    print_result "Internet connectivity confirmed"
else
    print_result "Internet connectivity issues detected"
fi

echo ""
echo "=== Analysis Complete ==="
echo ""
echo "Summary for CR200A Configuration:"
echo "- Current subnet: 192.168.1.0/24"
echo "- Router IP: 192.168.1.1"
echo "- Archer A6 IP: 192.168.1.2 (target gateway for 192.168.2.0/24)"
echo "- Recommended DHCP range: 192.168.1.11-254"
echo "- Infrastructure IPs: 192.168.1.2-192.168.1.10"
echo ""
echo "Ready to proceed with CR200A configuration using the guide in:"
echo "  cr200a-config-guide.md"
