---
name: netcheck
description: Diagnose Windows networking (adapters, IP/DNS, latency, listening ports + owning apps, firewall status). Use for internet issues, slow connections, or checking open ports.
---
Run read-only PowerShell checks:
1. Active network adapters, IPv4/IPv6, gateway, and DNS servers.
2. Ping test to `1.1.1.1` and DNS lookup for `google.com`.
3. Listening TCP ports with the owning process name and PID.
4. Windows Firewall profile status (Domain/Private/Public).
Highlight anything broken or unexpected. Do not change settings without approval.