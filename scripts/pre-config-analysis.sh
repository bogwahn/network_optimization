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

# Portable helpers (work on both macOS and Linux).
OS_NAME="$(uname -s)"

# Ping a host COUNT times (default 1) with a short, portable per-packet timeout.
# macOS `ping -W` expects milliseconds, whereas Linux `ping -W` expects seconds,
# so a naive `-W 1000` would wait 1000s per unreachable host on Linux.
ping_host() {
    local host="$1" count="${2:-1}"
    if [ "$OS_NAME" = "Darwin" ]; then
        ping -c "$count" -W 1000 "$host" >/dev/null 2>&1
    else
        ping -c "$count" -W 1 "$host" >/dev/null 2>&1
    fi
}

# Detect the primary network interface (the one carrying the default route).
primary_iface() {
    if [ "$OS_NAME" = "Darwin" ]; then
        route -n get default 2>/dev/null | awk '/interface:/{print $2; exit}'
    else
        ip route show default 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="dev"){print $(i+1); exit}}'
    fi
}

# Detect the primary IPv4 address configured on the given interface.
iface_ipv4() {
    local iface="$1"
    [ -z "$iface" ] && return 0
    if [ "$OS_NAME" = "Darwin" ]; then
        ifconfig "$iface" 2>/dev/null | awk '/inet /{print $2; exit}'
    else
        ip -4 addr show "$iface" 2>/dev/null | awk '/inet /{print $2; exit}' | cut -d/ -f1
    fi
}

IFACE="$(primary_iface)"

echo "1. Current Network Configuration"
echo "================================"

# Current IP and network info
print_result "Primary interface: ${IFACE:-<none detected>}"

CURRENT_IP="$(iface_ipv4 "$IFACE")"
print_result "Current IP: $CURRENT_IP"

if [ "$OS_NAME" = "Darwin" ]; then
    CURRENT_MASK=$(ifconfig "$IFACE" 2>/dev/null | awk '/inet /{print $4; exit}')
    DEFAULT_GW=$(netstat -rn | awk -v iface="$IFACE" '/^default/ && $0 ~ iface {print $2; exit}')
else
    CURRENT_MASK=$(ip -4 addr show "$IFACE" 2>/dev/null | awk '/inet /{print $2; exit}' | cut -d/ -f2)
    DEFAULT_GW=$(ip route show default 2>/dev/null | awk '{print $3; exit}')
fi
print_result "Current Netmask: $CURRENT_MASK"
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
if ping_host 192.168.1.1; then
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
if ping_host 192.168.1.2; then
    print_result "Device at 192.168.1.2 is accessible (likely Archer A6)"
else
    print_result "No device found at 192.168.1.2"
fi

echo ""
echo "4. Current DHCP Range Analysis"
echo "============================="

# Analyze current IP distribution
print_info "Current device IP distribution:"
arp -a | grep "192.168.1" | sed 's/.*(\([0-9.]*\)).*/\1/' | sort -V | while read -r ip; do
    octet=$(echo "$ip" | cut -d. -f4)
    if [ "$octet" -le 10 ]; then
        echo "  $ip - Infrastructure range (≤ .10)"
    elif [ "$octet" -ge 11 ] && [ "$octet" -le 100 ]; then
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
if ping_host 192.168.2.1; then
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
if ping_host 8.8.8.8; then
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
