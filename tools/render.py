# -*- coding: utf-8 -*-
"""render.py — SVG 母版转 PNG（交付包自含渲染器，1:1 像素）。

用本机 Edge/Chrome headless 截图；独立临时 profile，用完即删；
隐藏滚动条并按 PNG IHDR 校验尺寸 = 画布 × scale。仅标准库。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def find_browser() -> str:
    """从环境变量与 PATH 探测 Edge/Chrome，不在源码内写任何账户路径。"""
    override = os.environ.get("BROWSER_PATH")
    if override and Path(override).exists():
        return override
    candidates = []
    for env in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base = os.environ.get(env)
        if base:
            candidates += [Path(base) / "Microsoft/Edge/Application/msedge.exe",
                           Path(base) / "Google/Chrome/Application/chrome.exe"]
    for name in ("msedge", "chrome", "microsoft-edge"):
        found = shutil.which(name)
        if found:
            candidates.append(Path(found))
    for p in candidates:
        if p.exists():
            return str(p)
    raise SystemExit("ABORT: browser not found (set BROWSER_PATH to an Edge/Chrome executable)")


def tmp_dir() -> str:
    return os.environ.get("TMPDIR") or os.environ.get("TEMP") or "."


def svg_size(p: Path) -> tuple[int, int]:
    import xml.etree.ElementTree as ET
    root = ET.fromstring(p.read_text(encoding="utf-8"))
    w, h = root.get("width"), root.get("height")
    return int(float(w)), int(float(h))


def png_size(p: Path) -> tuple[int, int]:
    d = p.read_bytes()[:33]
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("ABORT: invalid PNG " + str(p))
    return struct.unpack(">II", d[16:24])


def render(svg: Path, out: Path, scale: int = 1, timeout: int = 90) -> dict:
    w, h = svg_size(svg)
    tmp = Path(tempfile.mkdtemp(prefix="wprender_", dir=tmp_dir()))
    try:
        html = tmp / "page.html"
        html.write_text(
            '<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
            'html,body{margin:0;padding:0;overflow:hidden;background:#fff}'
            'svg{display:block}</style></head><body>'
            + svg.read_text(encoding="utf-8") + "</body></html>", encoding="utf-8")
        profile = tmp / "profile"
        cmd = [find_browser(), "--headless", "--disable-gpu", "--no-first-run",
               f"--user-data-dir={profile}", f"--screenshot={out}",
               f"--window-size={w},{h}", f"--force-device-scale-factor={scale}",
               "--hide-scrollbars", "--default-background-color=FFFFFFFF",
               html.as_uri()]
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ok = False
        while time.time() - t0 < timeout:
            time.sleep(0.4)
            if out.exists() and out.stat().st_size > 0:
                ok = True
                break
            if proc.poll() is not None:
                ok = out.exists() and out.stat().st_size > 0
                break
        if not ok:
            ps = ("Get-CimInstance Win32_Process -Filter \"Name like '%msedge%' or Name like '%chrome%'\" "
                  f"| Where-Object {{$_.CommandLine -like '*{profile.as_posix()}*'}} "
                  "| ForEach-Object { Stop-Process -Id $_.ProcessId -Force }")
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True)
            raise SystemExit(f"ABORT: render timeout {timeout}s: {svg}")
        proc.terminate()
        ew, eh = png_size(out)
        expect = (w * scale, h * scale)
        if (ew, eh) != expect:
            raise SystemExit(f"ABORT: PNG {ew}x{eh} != {expect[0]}x{expect[1]}: {svg}")
        return {"svg": str(svg), "out": str(out), "canvas": [w, h],
                "png": [ew, eh], "scale": scale, "seconds": round(time.time() - t0, 1)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--svg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=int, default=1)
    a = ap.parse_args()
    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()  # 防输出短路：旧 PNG 存在会跳过实际渲染
    print(json.dumps(render(Path(a.svg).resolve(), out, a.scale), ensure_ascii=False))


if __name__ == "__main__":
    main()
