# Static IP Requirements Analysis

## Devices Currently Requiring Static IP Assignments

Based on the network discovery, the following devices should have static IP assignments to ensure consistent network access:

### Critical Infrastructure Devices

1. **LaHaciendaNAS (192.168.1.174)**

- **Current IP:** 192.168.1.174
- **MAC Address:** 78:72:64:41:74:f9
- **Reason:** Network storage server - requires consistent IP for SMB shares, automated backups, and service reliability
- **Priority:** HIGH - Essential for file sharing functionality

2. **LaHaciendaM4 (192.168.1.150)**

   - **Current IP:** 192.168.1.150  
   - **MAC Address:** 14:98:77:43:25:80
   - **Reason:** Primary workstation - may host services or have port forwarding rules
   - **Priority:** HIGH - Main production machine
2. **LaHaciendaM1 (192.168.1.21)**
   - **Current IP:** 192.168.1.21  
   - **MAC Address:** 14:98:77:43:25:80
   - **Reason:** Primary workstation - may host services or have port forwarding rules
   - **Priority:** HIGH - Main production machine

2. **LaHaciendaMini (192.168.1.22)**
   - **Current IP:** 192.168.1.22
   - **MAC Address:** 40:6c:8f:5:e8:e7  
   - **Reason:** Secondary workstation - likely provides services or acts as build/test server
   - **Priority:** MEDIUM - Supporting production machine

4. **Secondary Router (192.168.1.2)**
   - **Current IP:** 192.168.1.2
   - **MAC Address:** 98:da:c4:f2:b3:22
   - **Reason:** Network infrastructure device (CR200A or Archer A6) - needs consistent IP for management
   - **Priority:** HIGH - Network infrastructure

## Static IP Assignment Strategy

### Recommended IP Allocation Scheme

- **Infrastructure:** 192.168.1.0-192.168.1.19 (Routers, switches, access points)
- **Servers/NAS:** 192.168.1.20-192.168.1.39 (File servers, application servers)  
- **Workstations:** 192.168.1.40-192.168.1.59 (Desktop/laptop computers)
- **IoT/Devices:** 192.168.1.60-192.168.1.99 (Smart devices, printers, etc.)
- **DHCP Pool:** 192.168.1.100-192.168.1.254 (Dynamic assignments)

### Current Assignments to Preserve

Since devices are already functioning at their current IPs, recommend maintaining current assignments initially:

- 192.168.1.2 → Secondary Router  
- 192.168.1.21 → LaHaciendaM1
- 192.168.1.22 → LaHaciendaMini  
- 192.168.1.174 → LaHaciendaNAS
- 192.168.1.153 → LaHaciendaSyn

### Implementation Method

Configure DHCP reservations on the primary router (192.168.1.1) rather than static IP configuration on individual devices. This provides:

- Centralized IP management
- Automatic DNS registration  
- Consistent behavior across reboots
- Easy modification without touching individual devices
