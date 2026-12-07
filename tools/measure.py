# -*- coding: utf-8 -*-
"""measure.py — 用 Edge headless 实测 SVG 文本宽度（真实渲染 getBBox）。

批量接口：Plan 收集所有 (id, text, size) 候选，一次浏览器启动测完，
再在本地按 max_width 逐档收敛字号。仅标准库 + 本机 Edge/Chrome。
"""
from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

FONT = "Noto Sans SC, Microsoft YaHei, sans-serif"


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


def measure(items: list[dict]) -> dict:
    """items: [{id, text, size}] -> {id: {width: float, bbox_h: float, size: int}}"""
    if not items:
        return {}
    texts = "".join(
        f'<text id="t{i}" x="0" y="200" font-family="{FONT}" font-size="{it["size"]}">'
        f'{html.escape(str(it["text"]))}</text>'
        for i, it in enumerate(items)
    )
    script = (
        "var ids=" + json.dumps([f"t{i}" for i in range(len(items))]) + ";"
        "var out={};ids.forEach(function(id){var b=document.getElementById(id).getBBox();"
        "out[id]={width:b.width,bbox_h:b.height};});"
        "document.getElementById('r').textContent=JSON.stringify(out);"
    )
    doc = (
        '<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>'
        f'<svg width="6000" height="400" xmlns="http://www.w3.org/2000/svg">{texts}</svg>'
        '<pre id="r"></pre><script>' + script + '</script></body></html>'
    )
    tmp = Path(tempfile.mkdtemp(prefix="wpmeasure_", dir=tmp_dir()))
    try:
        page = tmp / "m.html"
        page.write_text(doc, encoding="utf-8")
        profile = tmp / "profile"
        cmd = [find_browser(), "--headless", "--disable-gpu", "--no-first-run",
               f"--user-data-dir={profile}", "--virtual-time-budget=3000",
               "--dump-dom", page.as_uri()]
        r = subprocess.run(cmd, capture_output=True, timeout=90)
        dom = r.stdout.decode("utf-8", errors="replace")
        marker = '<pre id="r">'
        if marker not in dom:
            raise SystemExit("ABORT: measure DOM marker missing: " + dom[:400])
        payload = dom.split(marker, 1)[1].split("</pre>", 1)[0]
        raw = json.loads(html.unescape(payload))
        out = {}
        for i, it in enumerate(items):
            b = raw[f"t{i}"]
            out[it["id"]] = {"width": round(b["width"], 2), "bbox_h": round(b["bbox_h"], 2),
                             "size": it["size"]}
        return out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class Plan:
    """批量字号收敛计划：先收集候选，一次 measure，再选取不溢出最大字号。"""

    def __init__(self) -> None:
        self.jobs: list[dict] = []

    def add(self, key: str, text: str, max_width: float, hi: int, lo: int, step: int = 2) -> None:
        sizes = list(range(hi, lo - 1, -step))
        self.jobs.append({"key": key, "text": text, "max_width": max_width,
                          "sizes": sizes})
        for s in sizes:
            self.jobs[-1].setdefault("ids", []).append(f"{key}__{s}")

    def resolve(self) -> dict:
        items = []
        for job in self.jobs:
            for s, ident in zip(job["sizes"], job["ids"]):
                items.append({"id": ident, "text": job["text"], "size": s})
        got = measure(items)
        result = {}
        for job in self.jobs:
            fit = None
            for s, ident in zip(job["sizes"], job["ids"]):
                g = got[ident]
                if g["width"] <= job["max_width"]:
                    fit = {"size": s, "width": g["width"], "bbox_h": g["bbox_h"],
                           "overflow": 0, "max_width": job["max_width"], "text": job["text"]}
                    break
            if fit is None:
                g = got[job["ids"][-1]]
                fit = {"size": job["sizes"][-1], "width": g["width"], "bbox_h": g["bbox_h"],
                       "overflow": 1, "max_width": job["max_width"], "text": job["text"]}
            result[job["key"]] = fit
        return result


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(measure(data), ensure_ascii=False, indent=2))
