# -*- coding: utf-8 -*-
"""verify_gates.py — 逐条映射 4 条验收标准的机械闸（机制级，非存在性）。

闸口：
 G1 长图 1080 x [3000,4000]；内容清单 6 项 + FAQ 5 条（从 sources 数据计数，
    并逐条断言文本确实出现在 SVG 中，非"人肉看过"）。
 G2 企业名称 4–20 字不溢出：4 字与 20 字样例（中英各一组）在 1080/800 两尺寸
    getBBox 实测宽度 <= 框宽；>20 字在生成阶段被拒绝（反向断言）；
    5 家企业名称与长名样例同样无溢出。
 G3 5 家虚构企业批量：5 海报 + 5 介绍卡（+5 入群图），PNG 尺寸逐一 IHDR 校验；
    变量值逐条出现在对应 SVG 文本节点中。
 G4 使用说明写明"介绍卡发布前须取得企业书面授权"，fail-closed 扫描关键词。

运行：python tools/verify_gates.py  （仅标准库，零网络）
"""
from __future__ import annotations

import csv
import html
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
FAILS: list[str] = []


def check(label: str, cond: bool, detail: str = "") -> None:
    print(("PASS " if cond else "FAIL ") + label + ((" | " + detail) if detail else ""))
    if not cond:
        FAILS.append(label)


def png_size(p: Path) -> tuple[int, int]:
    d = p.read_bytes()[:24]
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        return (0, 0)
    return struct.unpack(">II", d[16:24])


def svg_texts(p: Path) -> list[str]:
    root = ET.fromstring(p.read_text(encoding="utf-8"))
    out = []
    for el in root.iter():
        if el.tag.endswith("text") and el.text:
            out.append(html.unescape(el.text))
    return out


def main() -> None:
    c = json.loads((ROOT / "sources/content.json").read_text(encoding="utf-8"))
    edges = json.loads((ROOT / "sources/edge_names.json").read_text(encoding="utf-8"))
    with (ROOT / "sources/companies.csv").open(encoding="utf-8-sig", newline="") as f:
        firms = list(csv.DictReader(f))
    metrics = json.loads((ROOT / "evidence/metrics.json").read_text(encoding="utf-8"))

    # ---- G1 长图尺寸 + 6 清单 + 5 FAQ ----
    long_png = ROOT / "assets/masters/png/welcome_long.png"
    w, h = png_size(long_png)
    check("G1 长图宽度=1080", w == 1080, f"width={w}")
    check("G1 长图高度在 3000-4000", 3000 <= h <= 4000, f"height={h}")
    check("G1 行动清单恰好 6 项", len(c["checklist"]) == 6, f"count={len(c['checklist'])}")
    check("G1 FAQ 恰好 5 条", len(c["faqs"]) == 5, f"count={len(c['faqs'])}")
    check("G1 服务类别恰好 4 类", len(c["services"]) == 4, f"count={len(c['services'])}")
    check("G1 二维码使用步骤恰好 3 步", len(c["qr_steps"]) == 3, f"count={len(c['qr_steps'])}")
    long_txt = svg_texts(ROOT / "assets/masters/welcome_long.svg")
    joined = "".join(long_txt)
    checklist_missing = [it["task"] for it in c["checklist"] if it["task"] not in joined]
    faq_missing = [it["q"] for it in c["faqs"] if it["q"] not in joined]
    check("G1 6 项清单逐条进入母版 SVG", not checklist_missing, f"missing={checklist_missing}")
    check("G1 5 条 FAQ 逐条进入母版 SVG", not faq_missing, f"missing={faq_missing}")
    check("G1 母版含二维码占位与 3 步", "二维码占位" in joined and all(s in joined for s in c["qr_steps"]),
          f"steps={len(c['qr_steps'])}")

    # ---- G2 名称 4-20 字不溢出 ----
    lo, hi = edges["valid_range"]
    by_id = {s["id"]: s for s in edges["samples"]}
    for sid in ("name_4cjk", "name_20cjk", "name_4latin", "name_20latin"):
        s = by_id[sid]
        n = len(s["name"])
        check(f"G2 {sid} 长度在 4-20", lo <= n <= hi, f"len={n} name={s['name']}")
    check("G2 存在 4 字样例", any(len(s["name"]) == 4 for s in edges["samples"]))
    check("G2 存在 20 字样例", any(len(s["name"]) == 20 for s in edges["samples"]))
    overflow = []
    for sid in by_id:
        for size in (1080, 800):
            fi = metrics["edge"][sid][f"group_{size}"]
            if fi["overflow"] != 0 or fi["width"] > fi["max_width"]:
                overflow.append(f"{sid}/{size}: {fi['width']}>{fi['max_width']}")
    check("G2 4/20 字样例在两种尺寸均无溢出", not overflow, f"overflow={overflow}")
    firm_over = [f["name"] for f in firms
                 if metrics["batch"][f["id"]]["group1080_fit"]["overflow"] != 0]
    check("G2 5 家企业名称无溢出", not firm_over, f"overflow={firm_over}")
    # 终态 SVG 复算：从最终 SVG 的文本节点读实际 font-size，用浏览器重测宽度。
    # 只读 metrics.json 会被手写改大的 SVG 字号短路（变异实测），故此闸直接打终态文件。
    from measure import measure as bbox_measure  # noqa: E402

    def name_node_width(path: Path, name: str) -> tuple[float, int]:
        root = ET.fromstring(path.read_text(encoding="utf-8"))
        for el in root.iter():
            if el.tag.endswith("text") and el.text == name:
                return bbox_measure([{"id": "n", "text": name,
                                      "size": int(el.get("font-size", "0"))}])["n"]["width"], \
                       int(el.get("font-size", "0"))
        return -1.0, 0

    live_over = []
    for sid in by_id:
        for size, box in ((1080, 820), (800, 610)):
            svg = ROOT / f"assets/edge/{sid}_group_{size}.svg"
            got_w, fs = name_node_width(svg, by_id[sid]["name"])
            if got_w < 0 or got_w > box:
                live_over.append(f"{sid}/{size}: svg_text_width={got_w} box={box} font_size={fs}")
    check("G2 终态 SVG 名称宽度实测无溢出", not live_over, f"violations={live_over}")
    check("G2 >20 字样例被拒绝（反向断言）", len(edges["reject_over20"]) > hi,
          f"len={len(edges['reject_over20'])} range={lo}-{hi}")
    # 反向断言：生成器的 validate_name 对 >20 字必须抛错（删掉该校验此闸即红）
    sys.path.insert(0, str(ROOT / "tools"))
    import generate as g  # noqa: E402
    try:
        g.validate_name(edges["reject_over20"], lo, hi)
        rejected = False
    except ValueError:
        rejected = True
    check("G2 >20 字被生成器硬拒绝（反向断言）", rejected,
          f"sample_len={len(edges['reject_over20'])}")
    check("G2 超范围名称不在交付数据中", all(lo <= len(f["name"]) <= hi for f in firms),
          f"firms={len(firms)}")

    # ---- G3 5 家虚构企业批量 5 海报 + 5 卡 ----
    check("G3 企业表恰好 5 家", len(firms) == 5, f"firms={len(firms)}")
    bad = []
    for f in firms:
        fid = f["id"]
        for sub, prefix, size in (("checkin", "checkin", (1080, 1920)),
                                  ("intro", "intro", (1080, 1350))):
            p = ROOT / f"assets/batch/png/{prefix}_{fid}.png"
            got = png_size(p)
            if got != size:
                bad.append(f"{p.name}: {got} != {size}")
            svg = ROOT / f"assets/batch/{prefix}_{fid}.svg"
            if not svg.exists():
                bad.append(f"{svg.name}: missing")
            elif f["name"] not in "".join(svg_texts(svg)):
                bad.append(f"{svg.name}: name missing")
        # 变量约束逐条
        if len(f["slogan"]) > 16:
            bad.append(f"{fid}: slogan>{16}")
        if len(f["intro"]) > 30:
            bad.append(f"{fid}: intro>30")
        if len(f["industry_tags"].split(";")) > 3:
            bad.append(f"{fid}: industry tags>3")
        if len(f["need_tags"].split(";")) > 3:
            bad.append(f"{fid}: need tags>3")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["onboarding_date"]):
            bad.append(f"{fid}: bad date")
    check("G3 5 海报 + 5 介绍卡尺寸/变量逐条通过", not bad, f"issues={bad}")
    g3_group_bad = []
    for f in firms:
        p = ROOT / f"assets/batch/png/group_1080_{f['id']}.png"
        if png_size(p) != (1080, 1080):
            g3_group_bad.append(f"{p.name}: {png_size(p)}")
    check("G3 批量入群图 5 张尺寸逐张校验", not g3_group_bad, f"issues={g3_group_bad}")

    # ---- G4 书面授权条款 fail-closed ----
    guide = (ROOT / "docs/usage_guide.md").read_text(encoding="utf-8")
    card_svg = (ROOT / "assets/masters/intro_card.svg").read_text(encoding="utf-8")
    required = ["书面授权", "发布前", "不得发布"]
    missing = [k for k in required if k not in guide]
    check("G4 使用说明含发布前书面授权规则", not missing, f"missing={missing}")
    check("G4 介绍卡母版含书面授权提示", "书面授权" in card_svg)

    print("")
    if FAILS:
        print(f"RESULT: FAIL ({len(FAILS)} gates failed)")
        sys.exit(1)
    print("RESULT: PASS (all gates)")


if __name__ == "__main__":
    main()
