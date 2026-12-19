# KD Control

A Chromebook companion dashboard for a user-approved local control session.

## Important ChromeOS limitation

ChromeOS does not expose unrestricted host desktop control to ordinary Linux apps. This project runs inside the Chromebook Linux container and can manage only resources available to that container. It cannot silently control ChromeOS settings, the Chrome browser's host UI, lock screen, or other host-level surfaces.

## Current MVP

- Local-only web dashboard bound to `127.0.0.1`
- Explicit start/stop session
- Safe file browser rooted in the Linux home directory
- Allowlisted diagnostic commands (no arbitrary shell endpoint)
- Clear session state and audit log

This is not a remote-access service and does not expose the Chromebook to the internet or local network.

## Run

```bash
sudo apt update
sudo apt install -y python3 python3-venv
python3 app.py
```

Open `http://127.0.0.1:8765` on the Chromebook.

## Roadmap

Desktop screen capture and pointer/keyboard injection are platform-dependent and are not claimed by this MVP. They require a supported Linux desktop session and explicit local permissions.
