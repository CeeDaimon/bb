---
name: syshealth
description: Full Windows health check (CPU, RAM, C/D/E space, top processes, uptime, critical Event Viewer errors, Defender status). Use when checking PC health or diagnosing slowness/crashes.
---
Run a read-only PowerShell health audit and summarize clearly in a short table:
1. OS version, uptime, CPU load, RAM used/total.
2. Free/total GB on C:, D:, and E:.
3. Top 5 processes by CPU and top 5 by RAM.
4. Critical/Error events from System and Application logs in the last 24 hours (top 10 grouped).
5. Windows Defender real-time protection status and whether a reboot is pending.
Do not change or fix anything until asked.