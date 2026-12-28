#!/usr/bin/env python3
"""Live dashboard server for the KoiCheat project (read-only, localhost only).

Usage:
    python tools/live_server.py --port 8788
    # then open http://127.0.0.1:8788/ in a browser
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PROJECT = Path(__file__).resolve().parent.parent
DEMO_DIR = PROJECT / "docs" / "demo"
SKIP_DIRS = {".git", "__pycache__", "node_modules", "build", "dist"}
MAX_PREVIEW = 256 * 1024
SCREEN_DIR = Path(os.environ.get(
    "KOI_LIVE_DIR", r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\koi_live"))
ADB = Path(r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe")
_capture_started = False
_capture_lock = threading.Lock()

APPS_PAGE = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KoiCheat — Ứng dụng đang dùng</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; font: 13px/1.4 ui-monospace, "Cascadia Mono", Consolas, monospace;
         background: #0d1117; color: #c9d1d9; height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
  header { padding: 10px 16px; background: #161b22; border-bottom: 1px solid #30363d;
           display: flex; align-items: center; gap: 12px; flex: none; }
  h1 { font-size: 15px; margin: 0; color: #e6edf3; }
  .badge { padding: 2px 8px; border-radius: 999px; font-size: 11px; background: #1f6feb33;
           border: 1px solid #388bfd66; color: #79c0ff; text-decoration: none; }
  main { display: flex; gap: 1px; flex: 1; min-height: 0; background: #30363d; }
  .app { flex: 1; display: flex; flex-direction: column; min-width: 0; background: #0d1117; }
  .app h2 { font-size: 12px; margin: 0; padding: 7px 10px; background: #161b22;
            border-bottom: 1px solid #30363d; color: #c9d1d9; font-weight: 600;
            display: flex; justify-content: space-between; gap: 8px; }
  .app h2 span { color: #8b949e; font-weight: 400; }
  .app .frame { flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center; padding: 8px; }
  .app img { max-width: 100%; max-height: 100%; object-fit: contain; background: #000;
             border: 1px solid #30363d; border-radius: 8px; }
  .app.wide { flex: 1.35; }
</style></head><body>
<header>
  <h1>Ứng dụng đang thao tác</h1>
  <a class="badge" href="/">project files</a>
  <a class="badge" href="/screen">desktop + MuMu</a>
  <span class="badge">chỉ cửa sổ đang dùng • tự làm mới 0.7s</span>
  <span class="badge" id="clock">…</span>
</header>
<main>
  <div class="app wide">
    <h2>VISUAL STUDIO CODE <span>koi cheat — sửa source / chạy tool</span></h2>
    <div class="frame"><img id="vscode" alt="VSCode"></div>
  </div>
  <div class="app">
    <h2>MUMU PLAYER <span>Liên Quân — kiểm chứng trên Android root</span></h2>
    <div class="frame"><img id="mumu" alt="MuMu"></div>
  </div>
</main>
<script>
function tick() {
  const t = Date.now();
  document.getElementById("clock").textContent = new Date().toLocaleTimeString();
  document.getElementById("vscode").src = "/apps/vscode.jpg?t=" + t;
  document.getElementById("mumu").src = "/apps/mumu.jpg?t=" + t;
}
setInterval(tick, 700);
tick();
</script></body></html>
"""


def find_window_hwnd(substr: str) -> int | None:
    """Tìm HWND cửa sổ visible có title chứa substr (dùng ctypes, không cần thư viện ngoài)."""
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        found: list[int] = []
        EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def callback(hwnd, _lparam):
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return True
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            if substr.lower() in buf.value.lower():
                found.append(int(hwnd))
            return True

        user32.EnumWindows(EnumProc(callback), 0)
        return found[0] if found else None
    except Exception:
        return None

SCREEN_PAGE = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KoiCheat — Màn hình trực tiếp</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; font: 13px/1.4 ui-monospace, "Cascadia Mono", Consolas, monospace;
         background: #0d1117; color: #c9d1d9; height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
  header { padding: 10px 16px; background: #161b22; border-bottom: 1px solid #30363d;
           display: flex; align-items: center; gap: 12px; flex: none; }
  h1 { font-size: 15px; margin: 0; color: #e6edf3; }
  .badge { padding: 2px 8px; border-radius: 999px; font-size: 11px; background: #1f6feb33;
           border: 1px solid #388bfd66; color: #79c0ff; text-decoration: none; }
  main { display: flex; flex: 1; min-height: 0; }
  .left { flex: 1.55; display: flex; flex-direction: column; min-width: 0; border-right: 1px solid #30363d; }
  .right { flex: 1; display: flex; flex-direction: column; min-width: 0; }
  .pane { display: flex; flex-direction: column; flex: 1; min-height: 0; }
  .pane h2 { font-size: 12px; margin: 0; padding: 6px 10px; background: #161b22;
             border-bottom: 1px solid #30363d; color: #8b949e; font-weight: 600; }
  .pane img { width: 100%; height: 100%; object-fit: contain; background: #000; min-height: 0; }
  .log { flex: 1; overflow: auto; padding: 8px 12px; font-size: 11px; }
  .log div { padding: 1px 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .log .t { color: #8b949e; }
  .log .new { color: #3fb950; }
  a { color: #79c0ff; }
</style></head><body>
<header>
  <h1>KoiCheat — Live</h1>
  <a class="badge" href="/">project files</a>
  <span class="badge">desktop + MuMu • tự làm mới 0.7s</span>
  <span class="badge" id="clock">…</span>
</header>
<main>
  <div class="left">
    <div class="pane"><h2>MÀN HÌNH DESKTOP (Windows)</h2><img id="desktop" alt="desktop"></div>
  </div>
  <div class="right">
    <div class="pane" style="flex:1.25"><h2>MUMU PLAYER — LIÊN QUÂN (adb screencap)</h2><img id="mumu" alt="mumu"></div>
    <div class="pane" style="flex:0.75; border-top:1px solid #30363d"><h2>FILE THAY ĐỔI GẦN ĐÂY</h2><div class="log" id="changes"></div></div>
  </div>
</main>
<script>
function tick() {
  const t = Date.now();
  document.getElementById("clock").textContent = new Date().toLocaleTimeString();
  document.getElementById("desktop").src = "/screen/desktop.jpg?t=" + t;
  document.getElementById("mumu").src = "/screen/mumu.png?t=" + t;
}
async function refreshChanges() {
  try {
    const st = await (await fetch("/api/status")).json();
    const now = st.now;
    const files = st.files.slice().sort((a,b) => b.mtime - a.mtime).slice(0, 40);
    document.getElementById("changes").innerHTML = files.map(f => {
      const d = Math.max(0, Math.round(now - f.mtime));
      const age = d < 60 ? d + "s" : (d < 3600 ? Math.round(d/60) + "m" : Math.round(d/3600) + "h");
      const fresh = d < 120 ? ' class="new"' : '';
      return '<div' + fresh + '><span class="t">' + age.padStart(4) + ' trước</span>  ' + f.path + '  <span class="t">' + f.size + ' B</span></div>';
    }).join("");
  } catch (e) {}
}
setInterval(tick, 700);
setInterval(refreshChanges, 1500);
tick(); refreshChanges();
</script></body></html>
"""


def start_capture() -> None:
    """Chụp desktop + màn hình MuMu liên tục vào SCREEN_DIR."""
    global _capture_started
    with _capture_lock:
        if _capture_started:
            return
        _capture_started = True

    def loop() -> None:
        SCREEN_DIR.mkdir(parents=True, exist_ok=True)
        try:
            from PIL import ImageGrab
        except Exception:
            ImageGrab = None
        last_adb = 0.0
        last_win = 0.0
        while True:
            now = time.time()
            if ImageGrab is not None and now - last_win > 0.6:
                last_win = now
                try:
                    img = ImageGrab.grab()
                    img.save(SCREEN_DIR / "desktop.jpg", "JPEG", quality=72)
                except Exception:
                    pass
                for key, title in (("vscode", "Visual Studio Code"), ("mumu", "Android Device")):
                    try:
                        hwnd = find_window_hwnd(title)
                        if hwnd:
                            shot = ImageGrab.grab(window=hwnd)
                            if shot.width > 0 and shot.height > 0:
                                tmp = SCREEN_DIR / f"{key}.tmp"
                                shot.convert("RGB").save(tmp, "JPEG", quality=78)
                                tmp.replace(SCREEN_DIR / f"{key}.jpg")
                    except Exception:
                        pass
            if now - last_adb > 1.2 and ADB.exists():
                try:
                    proc = subprocess.run([str(ADB), "exec-out", "screencap", "-p"],
                                          capture_output=True, timeout=5)
                    if proc.returncode == 0 and proc.stdout[:4] == b"\x89PNG":
                        tmp = SCREEN_DIR / "mumu.tmp"
                        tmp.write_bytes(proc.stdout)
                        tmp.replace(SCREEN_DIR / "mumu.png")
                except Exception:
                    pass
                last_adb = now
            time.sleep(0.55)

    threading.Thread(target=loop, name="koi-screen-capture", daemon=True).start()

PAGE = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KoiCheat — Live</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; font: 13px/1.5 ui-monospace, "Cascadia Mono", Consolas, monospace;
         background: #0d1117; color: #c9d1d9; display: flex; flex-direction: column; height: 100vh; }
  header { padding: 12px 18px; background: #161b22; border-bottom: 1px solid #30363d;
           display: flex; align-items: center; gap: 14px; }
  header h1 { font-size: 16px; margin: 0; color: #e6edf3; }
  .badge { padding: 2px 8px; border-radius: 999px; font-size: 11px; background: #1f6feb33;
           border: 1px solid #388bfd66; color: #79c0ff; }
  .dot { width: 9px; height: 9px; border-radius: 50%; background: #3fb950; display: inline-block;
         box-shadow: 0 0 8px #3fb950; }
  main { display: flex; flex: 1; min-height: 0; }
  nav { width: 330px; overflow: auto; border-right: 1px solid #30363d; padding: 10px 8px; }
  section.viewer { flex: 1; overflow: auto; padding: 12px 16px; }
  .dir { color: #79c0ff; margin-top: 8px; font-weight: 700; }
  .file { padding: 2px 6px; border-radius: 5px; cursor: pointer; display: flex; justify-content: space-between; gap: 8px; }
  .file:hover { background: #1f2937; }
  .file.active { background: #1f6feb44; }
  .file .sz { color: #8b949e; font-size: 11px; }
  .file .modified { color: #d29922; font-size: 11px; }
  pre { margin: 0; white-space: pre-wrap; word-break: break-word; font-size: 12px; }
  .meta { color: #8b949e; margin-bottom: 8px; }
  code.md { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 12px; display: block; }
</style></head>
<body>
<header>
  <h1>KoiCheat — Live</h1>
  <a class="badge" href="/demo/" style="text-decoration:none;background:#2a1f0c;border-color:#6b4c16;color:#ffd27a">ESP DEMO</a>
  <span class="badge" id="project"></span>
  <span class="badge"><span class="dot"></span> auto-refresh 2s</span>
  <span class="badge" id="updated">…</span>
</header>
<main>
  <nav id="tree"><div class="meta">Đang tải…</div></nav>
  <section class="viewer"><div id="viewer" class="meta">Chọn một file bên trái để xem nội dung.</div></section>
</main>
<script>
let current = null;
const esc = s => s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
async function refresh() {
  try {
    const st = await (await fetch("/api/status")).json();
    document.getElementById("project").textContent = st.project;
    document.getElementById("updated").textContent = "cập nhật " + new Date().toLocaleTimeString();
    const nav = document.getElementById("tree");
    const groups = new Map();
    for (const f of st.files) {
      const parts = f.path.split("/");
      const top = parts.length > 1 ? parts[0] + "/" : "(root)";
      if (!groups.has(top)) groups.set(top, []);
      groups.get(top).push(f);
    }
    nav.innerHTML = "";
    for (const [top, files] of [...groups.entries()].sort((a,b)=>a[0].localeCompare(b[0]))) {
      const h = document.createElement("div"); h.className = "dir"; h.textContent = top; nav.appendChild(h);
      for (const f of files) {
        const d = document.createElement("div");
        d.className = "file" + (current === f.path ? " active" : "");
        const age = st.now - f.mtime;
        const fresh = age < 600 ? ' <span class="modified">•</span>' : '';
        d.innerHTML = "<span>" + esc(f.path.startsWith(top === "(root)" ? "" : top) ? f.path.slice(top === "(root)" ? 0 : top.length) : f.path) + fresh + "</span><span class=\\"sz\\">" + f.size + " B</span>";
        d.onclick = () => openFile(f.path);
        nav.appendChild(d);
      }
    }
  } catch (e) { document.getElementById("updated").textContent = "mất kết nối…"; }
}
async function openFile(path) {
  current = path;
  const r = await fetch("/api/file?path=" + encodeURIComponent(path));
  const data = await r.json();
  const v = document.getElementById("viewer");
  if (data.binary) { v.innerHTML = '<div class="meta">' + esc(path) + ' — binary (' + data.size + ' B)</div>'; }
  else { v.innerHTML = '<div class="meta">' + esc(path) + ' — ' + data.size + ' B</div><pre class="md">' + esc(data.text) + '</pre>'; }
  refresh();
}
setInterval(refresh, 2000);
refresh();
</script>
</body></html>
"""


def build_status() -> dict:
    files = []
    for path in sorted(PROJECT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(PROJECT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        try:
            stat = path.stat()
        except OSError:
            continue
        files.append({"path": rel.as_posix(), "size": stat.st_size, "mtime": stat.st_mtime})
    return {"now": time.time(), "project": str(PROJECT), "files": files}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:  # quiet
        pass

    def _json(self, obj: object) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_image(self, path: Path, content_type: str) -> None:
        try:
            body = path.read_bytes()
        except OSError:
            self.send_error(404, "not captured yet")
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/screen":
            body = SCREEN_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/screen/desktop.jpg":
            self._send_image(SCREEN_DIR / "desktop.jpg", "image/jpeg")
            return
        if parsed.path == "/screen/mumu.png":
            self._send_image(SCREEN_DIR / "mumu.png", "image/png")
            return
        if parsed.path == "/apps":
            body = APPS_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/apps/vscode.jpg":
            self._send_image(SCREEN_DIR / "vscode.jpg", "image/jpeg")
            return
        if parsed.path == "/apps/mumu.jpg":
            self._send_image(SCREEN_DIR / "mumu.jpg", "image/jpeg")
            return
        if parsed.path in ("/demo", "/demo/"):
            index = DEMO_DIR / "index.html"
            if not index.is_file():
                self.send_error(404, "demo missing")
                return
            body = index.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path.startswith("/demo/"):
            rel = parsed.path[len("/demo/"):]
            target = (DEMO_DIR / rel).resolve()
            try:
                target.relative_to(DEMO_DIR.resolve())
            except ValueError:
                self.send_error(403, "outside demo")
                return
            if not target.is_file():
                self.send_error(404)
                return
            body = target.read_bytes()
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/":
            body = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/status":
            self._json(build_status())
            return
        if parsed.path == "/api/file":
            name = parse_qs(parsed.query).get("path", [""])[0]
            target = (PROJECT / name).resolve()
            try:
                target.relative_to(PROJECT.resolve())
            except ValueError:
                self.send_error(403, "outside project")
                return
            if not target.is_file():
                self.send_error(404, "not found")
                return
            data = target.read_bytes()
            size = len(data)
            guess = mimetypes.guess_type(target.name)[0] or ""
            try:
                text = data[:MAX_PREVIEW].decode("utf-8")
                binary = False
            except UnicodeDecodeError:
                text = ""
                binary = True
            self._json({"text": text, "binary": binary, "size": size, "truncated": size > MAX_PREVIEW})
            return
        self.send_error(404)


def main() -> int:
    parser = argparse.ArgumentParser(description="KoiCheat live dashboard server")
    parser.add_argument("--port", type=int, default=8788)
    args = parser.parse_args()
    start_capture()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"KoiCheat live dashboard: http://127.0.0.1:{args.port}/  "
          f"screen: http://127.0.0.1:{args.port}/screen  (project: {PROJECT})", flush=True)
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
