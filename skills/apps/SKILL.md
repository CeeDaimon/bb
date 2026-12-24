---
name: apps
description: Audit installed apps, outdated packages via winget, startup items, and non-Microsoft running services. Use when managing apps or speeding up boot time.
---
Run read-only PowerShell checks:
1. `winget upgrade` to list outdated apps.
2. Startup programs (Run registry keys and Startup folders).
3. Running non-Microsoft / third-party services.
Flag anything unusual, slow on boot, or worth updating. Do not install, uninstall, or disable anything without approval.