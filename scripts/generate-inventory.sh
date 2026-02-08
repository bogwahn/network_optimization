#!/usr/bin/env bash
set -euo pipefail

# Generate a network inventory CSV compatible with xsv and column
# Output header: subnet,ip,hostname,mac,interface,status,notes
# Discovery source: ARP table (no active probing). Notes will be "arp-only".
#
# Usage:
#   chmod +x scripts/generate-inventory.sh   # first time only
#   ./scripts/generate-inventory.sh
#
# Output file:
#   inventory/network_inventory_YYYY-MM-DD.csv

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OUT_DIR="$REPO_ROOT/inventory"
DATE_STR="$(date +%F)"
OUT_FILE="$OUT_DIR/network_inventory_${DATE_STR}.csv"

mkdir -p "$OUT_DIR"

# Write CSV header
printf "%s\n" "subnet,ip,hostname,mac,interface,status,notes" > "$OUT_FILE"

# Parse ARP table and emit rows
# macOS arp formats examples:
#  ? (192.168.1.1) at 58:96:71:f3:94:f5 on en0 ifscope [ethernet]
#  LaHaciendaM1 (192.168.1.11) at e2:88:08:b1:ae:04 on en1 ifscope [ethernet]
#  ? (224.0.0.251) at 01:00:5e:00:00:fb on en1 ifscope permanent [ethernet]
#  ? (192.168.1.255) at ff:ff:ff:ff:ff:ff on en1 ifscope [ethernet]

arp -an | while IFS= read -r line; do
  # Extract IP
  ip="$(printf "%s" "$line" | sed -n 's/.*(\([0-9.]*\)).*/\1/p')"
  [[ -z "$ip" ]] && continue

  # Extract hostname (first token), blank if "?"
  host="$(printf "%s" "$line" | awk '{print $1}')"
  [[ "$host" == "?" ]] && host=""

  # Extract MAC (lowercased); may be "(incomplete)" or empty on some entries
  mac="$(printf "%s" "$line" | sed -n 's/.* at \([0-9A-Fa-f:]*\).*/\1/p' | tr '[:upper:]' '[:lower:]')"

  # Extract interface
  intf="$(printf "%s" "$line" | sed -n 's/.* on \([^ ]*\) .*/\1/p')"

  # Derive /24 subnet from IP
  subnet="${ip%.*}.0/24"

  # Status/Notes policy (simple, robust for now)
  status=""     # leave blank unless you want to set "unknown" explicitly
  notes="arp-only"

  # Emit row — strictly 7 columns, no trailing comma
  printf "%s,%s,%s,%s,%s,%s,%s\n" \
    "$subnet" "$ip" "$host" "$mac" "$intf" "$status" "$notes" >> "$OUT_FILE"

done

printf "Wrote %s\n" "$OUT_FILE"

