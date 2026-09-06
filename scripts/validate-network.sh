#!/bin/bash

# Network Validation Script for Multi-Subnet Setup
# Tests connectivity after CR200A configuration

echo "=== Network Configuration Validation ==="
echo "Date: $(date)"
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    if [ "$1" -eq 0 ]; then
        echo -e "${GREEN}✓ PASS${NC}: $2"
    else
        echo -e "${RED}✗ FAIL${NC}: $2"
    fi
}

print_info() {
    echo -e "${YELLOW}INFO${NC}: $1"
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

echo "1. Testing Basic Network Configuration..."
echo "----------------------------------------"

# Get current IP and interface
CURRENT_IP="$(iface_ipv4 "$IFACE")"
echo "Primary interface: ${IFACE:-<none detected>}"
echo "Current IP: $CURRENT_IP"

# Test gateway connectivity
echo ""
echo "2. Testing Gateway Connectivity..."
echo "----------------------------------"

ping_host 192.168.1.1 3
print_status $? "CR200A Router (192.168.1.1) reachable"

ping_host 192.168.1.2 3
print_status $? "Archer A6 Router (192.168.1.2) reachable"

# Test if 192.168.2.x subnet is reachable
echo ""
echo "3. Testing Secondary Subnet Access..."
echo "------------------------------------"

# Try to reach common IPs in 192.168.2.x subnet
ping_host 192.168.2.1 2
print_status $? "192.168.2.1 (likely Archer A6 LAN IP) reachable"

# Test a few common device IPs in the second subnet
for ip in 192.168.2.2 192.168.2.10 192.168.2.100; do
    if ping_host "$ip"; then
        print_status 0 "$ip reachable in secondary subnet"
        break
    fi
done

echo ""
echo "4. Checking Routing Table..."
echo "----------------------------"

# Check if static route exists
if netstat -rn | grep "192.168.2" > /dev/null 2>&1; then
    print_status 0 "Static route to 192.168.2.0/24 found"
    echo "Route details:"
    netstat -rn | grep "192.168.2"
else
    print_status 1 "No static route to 192.168.2.0/24 found"
    print_info "This may be normal if routing is handled by the gateway"
fi

echo ""
echo "5. Testing DNS Resolution..."
echo "---------------------------"

nslookup google.com > /dev/null 2>&1
print_status $? "DNS resolution working"

echo ""
echo "6. Network Interface Information..."
echo "-----------------------------------"

echo "Active network interfaces:"
ifconfig | grep -A 1 "inet.*192.168" | grep -v "127.0.0.1"

echo ""
echo "7. DHCP Range Validation..."
echo "---------------------------"

# Check if we're in the expected DHCP range
if [[ $CURRENT_IP =~ ^192\.168\.1\.([0-9]+)$ ]]; then
    LAST_OCTET=${BASH_REMATCH[1]}
    if [ "$LAST_OCTET" -ge 11 ] && [ "$LAST_OCTET" -le 254 ]; then
        print_status 0 "Current IP ($CURRENT_IP) is in expected DHCP range (192.168.1.11-254)"
    elif [ "$LAST_OCTET" -ge 2 ] && [ "$LAST_OCTET" -le 10 ]; then
        print_info "Current IP ($CURRENT_IP) is in infrastructure range (192.168.1.2-10)"
    else
        print_status 1 "Current IP ($CURRENT_IP) is outside expected ranges"
    fi
else
    print_info "Current IP ($CURRENT_IP) is not in 192.168.1.x range"
fi

echo ""
echo "8. Port Connectivity Tests..."
echo "-----------------------------"

# Test common ports on the router
for port in 80 443; do
    timeout 5 bash -c "</dev/tcp/192.168.1.1/$port" > /dev/null 2>&1
    print_status $? "Port $port accessible on CR200A (192.168.1.1)"
done

echo ""
echo "=== Validation Complete ==="
echo ""
echo "Next steps:"
echo "1. If secondary subnet tests fail, verify CR200A static route configuration"
echo "2. If routing issues persist, check firewall rules on CR200A"
echo "3. Ensure Archer A6 is properly configured for 192.168.2.0/24 subnet"
echo "4. Test specific devices on both subnets"
