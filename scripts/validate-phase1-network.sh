#!/bin/bash

CR200A_IP="${CR200A_IP:-192.168.1.1}"
ARCHER_IP="${ARCHER_IP:-192.168.1.2}"
ASUSTOR_IP="${ASUSTOR_IP:-192.168.1.174}"
SYNOLOGY_IP="${SYNOLOGY_IP:-}"
ASUSTOR_MAC="78:72:64:41:74:f9"
SYNOLOGY_MAC="90:09:d0:93:3e:77"

pass_count=0
fail_count=0

pass() {
    printf 'PASS: %s\n' "$1"
    pass_count=$((pass_count + 1))
}

fail() {
    printf 'FAIL: %s\n' "$1"
    fail_count=$((fail_count + 1))
}

check_ping() {
    local name="$1"
    local ip="$2"
    if ping -c 1 -W 1000 "$ip" >/dev/null 2>&1; then
        pass "$name ($ip) responds to ICMP"
    else
        fail "$name ($ip) does not respond to ICMP"
    fi
}

check_tcp() {
    local name="$1"
    local ip="$2"
    if nc -z -w 3 "$ip" 445 >/dev/null 2>&1; then
        pass "$name SMB TCP 445 is reachable"
    else
        fail "$name SMB TCP 445 is not reachable"
    fi
}

printf 'Phase 1 Network Validation\n\n'
printf 'Expected topology: CR200A is the sole router/DHCP/DNS authority; Archer A6 is an access point.\n\n'

if route -n get default 2>/dev/null | grep -q "gateway: $CR200A_IP"; then
    pass "Default route uses CR200A ($CR200A_IP)"
else
    fail "Default route does not use CR200A ($CR200A_IP)"
fi

check_ping "CR200A" "$CR200A_IP"
check_ping "Archer A6" "$ARCHER_IP"
check_ping "Asustor NAS" "$ASUSTOR_IP"
check_tcp "Asustor NAS" "$ASUSTOR_IP"

if ping -c 1 -W 1000 1.1.1.1 >/dev/null 2>&1; then
    pass "Internet IP reachability works"
else
    fail "Internet IP reachability fails"
fi

if dig +short +time=3 +tries=1 example.com >/dev/null 2>&1; then
    pass "DNS resolution works"
else
    fail "DNS resolution fails"
fi

if arp -an | grep -qi "$ASUSTOR_MAC"; then
    pass "Asustor MAC is present in the local ARP table"
else
    fail "Asustor MAC is absent from the local ARP table"
fi

if arp -an | grep -qi "$SYNOLOGY_MAC"; then
    pass "Synology MAC is present in the local ARP table"
elif [ -n "$SYNOLOGY_IP" ]; then
    fail "Synology MAC is absent from the local ARP table"
else
    printf 'INFO: Synology is not currently visible; rerun with SYNOLOGY_IP after it receives a current DHCP lease.\n'
fi

if [ -n "$SYNOLOGY_IP" ]; then
    check_ping "Synology NAS" "$SYNOLOGY_IP"
    check_tcp "Synology NAS" "$SYNOLOGY_IP"
fi

printf '\nSummary: %d passed, %d failed.\n' "$pass_count" "$fail_count"
exit "$fail_count"

set -u

CR200A_IP="192.168.1.1"
ARCHER_IP="192.168.1.2"
ASUSTOR_IP="${ASUSTOR_IP:-192.168.1.174}"
SYNOLOGY_IP="${SYNOLOGY_IP:-}"

passed=0
failed=0

check() {
    local description="$1"
    shift

    if "$@" > /dev/null 2>&1; then
        printf 'PASS: %s\n' "$description"
        passed=$((passed + 1))
    else
        printf 'FAIL: %s\n' "$description"
        failed=$((failed + 1))
    fi
}

check_smb() {
    local name="$1"
    local ip_address="$2"

    if [[ -z "$ip_address" ]]; then
        printf 'SKIP: %s SMB address has not been assigned yet\n' "$name"
        return
    fi

    check "$name responds to ping at $ip_address" ping -c 1 -W 1000 "$ip_address"
    check "$name SMB service responds on TCP 445" nc -z -w 3 "$ip_address" 445
}

printf 'Phase 1 Network Validation\n'
printf '==========================\n\n'

check "CR200A gateway responds at $CR200A_IP" ping -c 1 -W 1000 "$CR200A_IP"
check "Archer A6 access-point management interface responds at $ARCHER_IP" ping -c 1 -W 1000 "$ARCHER_IP"
check "DNS resolution works" nslookup google.com
check "Internet connectivity works" ping -c 1 -W 1000 1.1.1.1

printf '\nNAS Connectivity\n----------------\n'
check_smb "Asustor" "$ASUSTOR_IP"
check_smb "Synology" "$SYNOLOGY_IP"

printf '\nSummary: %d passed, %d failed\n' "$passed" "$failed"

if [[ "$failed" -gt 0 ]]; then
    exit 1
fi