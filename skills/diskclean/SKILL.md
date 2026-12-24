---
name: diskclean
description: Safe read-only disk usage audit and cleanup planner across C:, D:, and E:. Use when freeing disk space or finding huge/junk files.
---
Run a read-only PowerShell audit first:
1. Size of `$env:TEMP`, `C:\Windows\Temp` (if accessible), Downloads, and Recycle Bin.
2. Top 15 largest files (>500MB) across `$HOME`, `D:\`, and `E:\` (skip `C:\Windows` and system folders).
3. Present a ranked list of what is safe to clean and estimated GB recovered.
NEVER delete anything until the user explicitly confirms which items to remove.