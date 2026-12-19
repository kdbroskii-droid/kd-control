#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/share/kd-control"; BIN="$HOME/.local/bin"
mkdir -p "$DEST" "$BIN" "$HOME/.local/share/applications"
install -m 644 "$ROOT/app.py" "$DEST/app.py"
install -m 644 "$ROOT/mcp_server.py" "$DEST/mcp_server.py"
cat > "$BIN/kd-control" <<'LAUNCH'
#!/usr/bin/env bash
set -euo pipefail
python3 "$HOME/.local/share/kd-control/app.py" &
PID=$!
sleep 1
xdg-open http://127.0.0.1:8765 >/dev/null 2>&1 || true
wait "$PID"
LAUNCH
chmod +x "$BIN/kd-control"
cat > "$HOME/.local/share/applications/kd-control.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=KD Control
Comment=Local Chromebook Linux control dashboard
Exec=$BIN/kd-control
Terminal=true
Categories=Utility;Development;
DESKTOP
cat <<EOF
Installed. Launch KD Control from your Linux apps menu or run: $BIN/kd-control
Add this to ~/.codex/config.toml:

[mcp_servers.kd-control]
command = "python3"
args = ["$DEST/mcp_server.py"]
Restart Codex after saving the configuration.
EOF