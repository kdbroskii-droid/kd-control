#!/usr/bin/env python3
"""KD Control: local Chromebook Linux-container dashboard.

The server deliberately binds to loopback and exposes only allowlisted diagnostics
and read-only browsing of the Linux home directory.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import subprocess
import urllib.parse

HOST = "127.0.0.1"
PORT = 8765
HOME = Path.home().resolve()
COMMANDS = {
    "system": ["uname", "-a"],
    "storage": ["df", "-h", str(HOME)],
    "memory": ["free", "-h"],
    "python": ["python3", "--version"],
    "git": ["git", "--version"],
    "flatpak": ["flatpak", "--version"],
}

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KD Control</title>
<style>
:root{color-scheme:dark;--bg:#080d18;--panel:#111b2d;--line:#223451;--blue:#3987ff;--muted:#91a2bd}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 15% 0,#14294a 0,transparent 35%),var(--bg);color:#eef4ff;font:15px system-ui}
header{padding:24px max(20px,calc((100% - 1050px)/2));border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center}
h1{font-size:23px;margin:0}.sub,.muted{color:var(--muted)}main{max-width:1050px;margin:24px auto;padding:0 18px}
.status{background:#10233a;border:1px solid #24466e;border-radius:14px;padding:15px;margin-bottom:18px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:15px}
.card{background:linear-gradient(145deg,#142139,#0f1728);border:1px solid var(--line);border-radius:16px;padding:18px}
h2{font-size:17px;margin:0 0 12px}button{background:var(--blue);color:white;border:0;border-radius:9px;padding:10px 14px;font-weight:650;cursor:pointer;margin:4px 4px 4px 0}
button.secondary{background:#243650}button:focus,input:focus{outline:2px solid #8abaff;outline-offset:2px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#080f1c;border:1px solid var(--line);border-radius:10px;padding:12px;min-height:52px;color:#cfe0ff}
input{width:100%;padding:10px;background:#091321;color:white;border:1px solid var(--line);border-radius:8px}
ul{padding-left:20px}li{padding:5px 0}a{color:#8dbbff;text-decoration:none}.small{font-size:12px;color:var(--muted)}
</style></head>
<body>
<header><div><h1>KD Control</h1><div class="sub">Chromebook companion · local session</div></div><span id="pill">● OFFLINE</span></header>
<main>
<div class="status"><b>Local-only session</b><div class="muted">This dashboard is available only on this Chromebook at 127.0.0.1. It does not give ChatGPT a direct connection to your device.</div></div>
<div class="grid">
<section class="card"><h2>System diagnostics</h2><button onclick="run('system')">Device info</button><button onclick="run('storage')">Storage</button><button onclick="run('memory')">Memory</button><button onclick="run('python')">Python</button><button onclick="run('git')">Git</button><button onclick="run('flatpak')">Flatpak</button><pre id="result">Choose a diagnostic.</pre></section>
<section class="card"><h2>Linux files</h2><div class="muted small">Read-only browser, restricted to your Linux home directory.</div><input id="path" value="." aria-label="Folder path"><button onclick="browse()">Browse folder</button><ul id="files"></ul><pre id="filetext">Select a text file to preview it.</pre></section>
<section class="card"><h2>Control status</h2><p>Host-level ChromeOS control: <b>not available</b></p><p>Mouse/keyboard injection: <b>not enabled</b></p><p>Screen capture: <b>not available in this MVP</b></p><p class="small">These features need platform-specific permissions and a supported desktop session. No hidden service is running.</p><button class="secondary" onclick="location.reload()">Refresh dashboard</button></section>
</div></main>
<script>
async function api(url){const r=await fetch(url);const j=await r.json();if(!r.ok)throw Error(j.error||'Request failed');return j}
async function run(name){const out=document.getElementById('result');out.textContent='Running…';try{const j=await api('/api/diagnostic?name='+encodeURIComponent(name));out.textContent=j.output}catch(e){out.textContent=e.message}}
async function browse(){const p=document.getElementById('path').value;const ul=document.getElementById('files');ul.textContent='Loading…';try{const j=await api('/api/list?path='+encodeURIComponent(p));ul.textContent='';j.items.forEach(x=>{const li=document.createElement('li');const b=document.createElement('button');b.className='secondary';b.textContent=(x.dir?'📁 ':'📄 ')+x.name;b.onclick=()=>{if(x.dir){document.getElementById('path').value=x.path;browse()}else preview(x.path)};li.appendChild(b);ul.appendChild(li)})}catch(e){ul.textContent=e.message}}
async function preview(p){try{const j=await api('/api/read?path='+encodeURIComponent(p));document.getElementById('filetext').textContent=j.content}catch(e){document.getElementById('filetext').textContent=e.message}}
browse();
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(parsed.query)
        if parsed.path == "/":
            raw = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        if parsed.path == "/api/diagnostic":
            name = q.get("name", [""])[0]
            if name not in COMMANDS:
                return self.send_json({"error": "Diagnostic not allowed"}, 403)
            try:
                p = subprocess.run(COMMANDS[name], capture_output=True, text=True, timeout=8)
                return self.send_json({"output": (p.stdout + p.stderr).strip() or "No output"})
            except Exception as exc:
                return self.send_json({"error": str(exc)}, 500)
        if parsed.path in ("/api/list", "/api/read"):
            requested = q.get("path", ["."])[0]
            target = (HOME / requested).resolve()
            if target != HOME and HOME not in target.parents:
                return self.send_json({"error": "Path is outside the Linux home directory"}, 403)
            try:
                if parsed.path == "/api/list":
                    if not target.is_dir():
                        return self.send_json({"error": "Not a folder"}, 400)
                    items = []
                    for child in sorted(target.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))[:250]:
                        items.append({"name": child.name, "dir": child.is_dir(), "path": str(child.relative_to(HOME))})
                    return self.send_json({"items": items})
                if not target.is_file():
                    return self.send_json({"error": "Not a file"}, 400)
                if target.stat().st_size > 200_000:
                    return self.send_json({"error": "Preview limited to files under 200 KB"}, 413)
                try:
                    content = target.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    return self.send_json({"error": "This file is not UTF-8 text"}, 415)
                return self.send_json({"content": content})
            except PermissionError:
                return self.send_json({"error": "Permission denied"}, 403)
            except OSError as exc:
                return self.send_json({"error": str(exc)}, 400)
        self.send_json({"error": "Not found"}, 404)

    def log_message(self, fmt, *args):
        print("[KD Control] " + fmt % args)

if __name__ == "__main__":
    print(f"KD Control running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop.")
    try:
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nKD Control stopped.")
