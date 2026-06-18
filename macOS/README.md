# Clio Mac app assets

| File | Role |
|------|------|
| `app-icon.png` | Source artwork (1024×1024) — muse / scribe icon |
| `icon.png` | Generated 1024 PNG for iconutil |
| `AppIcon.icns` | Generated — do not edit by hand |
| `Clio.applescript` | Finder double-click handler |
| `Clio.launcher` | Bash fallback inside `.app` bundle |

```bash
./run.sh build-mac-app
```

Installs `/Applications/Clio.app` — opens `vault/` in Obsidian.
