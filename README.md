# KD Control

KD Control is a local Chromebook Linux dashboard plus a Model Context Protocol (MCP) server for Codex.

## What it can do

- Open a local dashboard at http://127.0.0.1:8765.
- Browse and preview text files in the Linux home folder.
- Give Codex MCP tools for system information, listing files, reading/writing text files, and running one allowlisted Linux command at a time.
- Package the dashboard as a Debian .deb for ChromeOS Linux.

## ChromeOS boundary

This runs inside the Linux container. It does not provide unrestricted control of the ChromeOS host, Chrome browser UI, lock screen, or other host-only surfaces. The MCP server uses stdio and is intended for a local Codex process; it does not open a network port.

## Install from source

```bash
sudo apt update
sudo apt install -y python3 git
git clone -b build/kd-control-v1 https://github.com/kdbroskii-droid/kd-control.git
cd kd-control
bash install.sh
```

Launch KD Control from the Linux apps menu or run:

```bash
~/.local/bin/kd-control
```

## Connect to Codex

The installer prints the exact configuration path. Add this to `~/.codex/config.toml`:

```toml
[mcp_servers.kd-control]
command = "python3"
args = ["/home/YOUR_LINUX_USERNAME/.local/share/kd-control/mcp_server.py"]
```

Replace the example home path with the path printed by the installer. Restart Codex after saving. Codex must be installed and running in an environment that can access the Chromebook Linux filesystem.

## Build a Debian package

The GitHub Actions workflow builds a .deb artifact when packaging files change on this branch. You can also build locally:

```bash
sudo apt install -y dpkg-dev
bash packaging/build-deb.sh
```

The output is in `dist/kd-control_1.0.0_all.deb`.

## MCP tools

- `system_info`
- `list_files`
- `read_file`
- `write_file`
- `run_command`

File tools are restricted to the Linux home folder. Commands are executed without a shell, with a 60-second timeout and an executable allowlist. The allowlist includes common development commands such as Git, Python, pip and pytest. Do not use this as a substitute for reviewing commands before running them.

## Current limitations

The dashboard is a local Linux-container app, not a ChromeOS desktop automation agent. Screen capture and host-level mouse/keyboard injection are not included.
