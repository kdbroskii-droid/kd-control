#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/dist}"
PKG="$OUT/pkg"
mkdir -p "$PKG/DEBIAN" "$PKG/usr/lib/kd-control" "$PKG/usr/bin" "$PKG/usr/share/applications"
install -m 644 "$ROOT/app.py" "$PKG/usr/lib/kd-control/app.py"
install -m 644 "$ROOT/mcp_server.py" "$PKG/usr/lib/kd-control/mcp_server.py"
cat > "$PKG/usr/bin/kd-control" <<'LAUNCH'
#!/bin/sh
python3 /usr/lib/kd-control/app.py &
PID=$!
sleep 1
xdg-open http://127.0.0.1:8765 >/dev/null 2>&1 || true
wait "$PID"
LAUNCH
chmod 755 "$PKG/usr/bin/kd-control"
cat > "$PKG/usr/share/applications/kd-control.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=KD Control
Comment=Local Chromebook Linux control dashboard
Exec=kd-control
Terminal=true
Categories=Utility;Development;
DESKTOP
cat > "$PKG/DEBIAN/control" <<'CONTROL'
Package: kd-control
Version: 1.0.0
Section: utils
Priority: optional
Architecture: all
Depends: python3
Maintainer: KD Control Project
Description: Local Chromebook Linux dashboard and Codex MCP server
CONTROL
mkdir -p "$OUT"
dpkg-deb --build "$PKG" "$OUT/kd-control_1.0.0_all.deb"