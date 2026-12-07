# -*- coding: utf-8 -*-
"""generate.py — 新会员线上欢迎包可编辑母版 + 批量示例生成器。

从 sources/content.json + sources/companies.csv + sources/edge_names.json 读取内容与变量，
用真实字宽实测收敛字号，生成 SVG 可编辑源（assets/），渲染脚本另行出 PNG。

运行：python tools/generate.py
依赖：Python 3.11+ 标准库；浏览器（Edge/Chrome，字宽实测用）。
"""
from __future__ import annotations

import csv
import html
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from measure import Plan  # noqa: E402

P = "#1F2A44"
S = "#E8DCC8"
A = "#E4572E"
W = "#FFFFFF"
INK = "#1F2A44"
MUTED = "#5A6579"
FONT = "Noto Sans SC, Microsoft YaHei, sans-serif"


def esc(x: str) -> str:
    return html.escape(str(x), quote=True)


def svg_open(w: int, h: int, extra_defs: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}"><defs>{extra_defs}</defs>')


def bg(w: int, h: int, color: str = "#F7F5F0") -> str:
    return f'<rect width="{w}" height="{h}" fill="{color}"/>'


def rect(x: float, y: float, w: float, h: float, fill: str = "none",
         rx: float = 0, stroke: str = "none", sw: float = 0, op: float = 1) -> str:
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')


def circle(cx: float, cy: float, r: float, fill: str = "none", stroke: str = "none", sw: float = 0, op: float = 1) -> str:
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')


def text(x: float, y: float, s: str, size: int = 28, fill: str = INK,
         weight: int = 400, anchor: str = "start", op: float = 1, ls: float = 0) -> str:
    ls_attr = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
            f'opacity="{op}"{ls_attr}>{esc(s)}</text>')


def wordmark(cx: float, y: float, c: dict, scale: float = 1, color: str = W) -> str:
    wm = c["wordmark"]
    sub = c["wordmark_sub"]
    return (text(cx, y, wm, round(30 * scale), color, 700, "middle", ls=round(2 * scale)) +
            text(cx, y + round(26 * scale), sub, round(11 * scale), S, 400, "middle", op=0.85, ls=round(2 * scale)))


def wrap_lines(s: str, per: int) -> list[str]:
    return [s[i:i + per] for i in range(0, len(s), per)] or [""]


# ---------- 母版 1：电子欢迎长图 1080 x 3800（订单区间 3000–4000 内） ----------
def welcome_long(c: dict, metrics: dict) -> str:
    WID, HEI = 1080, 3800
    d = [svg_open(WID, HEI),
         bg(WID, HEI, "#F7F5F0"),
         rect(0, 0, WID, 560, P),
         circle(980, 90, 210, A, op=0.10),
         circle(120, 520, 170, S, op=0.08),
         rect(0, 556, WID, 4, A),
         wordmark(540, 90, c, 1.0, W),
         text(80, 250, c["welcome"]["headline"][0], 86, W, 700),
         text(80, 360, c["welcome"]["headline"][1], 86, A, 700),
         text(82, 440, c["welcome"]["subtitle"], 30, S, 400),
         rect(80, 620, 10, 70, A),
         text(110, 660, "写在入驻第一天", 40, P, 700),
         ]
    for i, ln in enumerate(c["welcome"]["paragraph"]):
        d.append(text(110, 730 + i * 48, ln, 28, MUTED))
    # 4 类服务
    d += [text(80, 970, "平台提供的 4 类服务", 38, P, 700),
          rect(80, 992, 300, 4, A)]
    cards = c["services"]
    for i, sv in enumerate(cards):
        col, row = i % 2, i // 2
        x, y = 80 + col * 492, 1040 + row * 300
        d += [rect(x, y, 452, 260, W, 18, S, 2),
              rect(x, y, 452, 10, A, 18),
              circle(x + 66, y + 78, 34, P),
              text(x + 66, y + 92, sv["no"], 30, W, 700, "middle"),
              text(x + 120, y + 88, sv["title"], 34, P, 700)]
        for j, ln in enumerate(sv["lines"]):
            d.append(text(x + 36, y + 160 + j * 42, ln, 25, MUTED))
    # 30 天行动清单（6 项）
    d += [text(80, 1740, "入驻 30 天行动清单（6 项）", 38, P, 700),
          rect(80, 1762, 440, 4, A)]
    for i, it in enumerate(c["checklist"]):
        y = 1830 + i * 96
        d += [circle(104, y, 26, P),
              text(104, y + 9, str(i + 1), 24, W, 700, "middle"),
              text(154, y - 6, it["day"], 22, A, 700),
              text(154, y + 26, it["task"], 28, INK, 500)]
    # 二维码占位 + 3 步
    qy = 2440
    d += [text(80, qy, "会员端二维码 · 3 步上手", 38, P, 700),
          rect(80, qy + 22, 400, 4, A),
          rect(80, qy + 70, 300, 300, W, 12, P, 3),
          rect(104, qy + 94, 252, 252, "#F0EDE6", 6)]
    # 占位二维码图形（非真实码，明确标注占位）
    d.append(rect(126, qy + 116, 208, 208, W, 4, P, 2))
    for r in range(5):
        for col in range(5):
            if (r * 5 + col) % 3 != 1:
                d.append(rect(146 + col * 36, qy + 136 + r * 36, 22, 22, P, 3))
    d.append(text(230, qy + 216, "二维码占位", 22, A, 700, "middle"))
    d.append(text(230, qy + 350, "（上线前替换为真实会员端二维码）", 20, MUTED, 400, "middle"))
    for i, st in enumerate(c["qr_steps"]):
        y = qy + 110 + i * 92
        d += [circle(456, y, 24, A),
              text(456, y + 9, str(i + 1), 22, W, 700, "middle"),
              text(500, y + 9, st, 27, INK, 500)]
    # FAQ 5 条（每条 128px 行距，Q 一行 + A 最多两行，彼此不重叠）
    fy = 2910
    d += [text(80, fy, "常见问题（5 条）", 38, P, 700),
          rect(80, fy + 22, 280, 4, A)]
    for i, it in enumerate(c["faqs"]):
        y = fy + 92 + i * 128
        d += [rect(80, y - 42, 920, 120, "#FFFFFF", 10),
              text(96, y, "Q", 24, A, 700),
              text(132, y, it["q"], 26, P, 700)]
        for j, ln in enumerate(it["a"]):
            d.append(text(132, y + 38 + j * 30, ln, 22, MUTED))
    d += [rect(0, 3740, WID, 60, P),
          text(80, 3778, c["wordmark"] + " · " + c["wordmark_sub"], 20, W, 500),
          text(1000, 3778, "模板示例 · 名称与数据均为虚构", 18, S, 400, "end")]
    d.append("</svg>")
    return "".join(d)


# ---------- 母版 2：入群欢迎图（双尺寸） ----------
def group_image(c: dict, name: str, fit_info: dict, w: int, h: int) -> str:
    k = w / 1080
    name_size = fit_info["size"]
    d = [svg_open(w, h), bg(w, h, P),
         circle(w - 60 * k, 70 * k, 220 * k, A, op=0.10),
         circle(70 * k, h - 40 * k, 180 * k, S, op=0.08),
         wordmark(w / 2, 120 * k, c, k, W),
         text(w / 2, 300 * k, "欢迎新会员", round(58 * k), S, 700, "middle", ls=round(4 * k)),
         rect(w / 2 - 180 * k, 330 * k, 360 * k, 4 * k, A),
         text(w / 2, 430 * k, "热烈欢迎", round(30 * k), W, 400, "middle"),
         text(w / 2, 540 * k, name, name_size, A, 700, "middle"),
         text(w / 2, 600 * k, "加入社群", round(34 * k), W, 500, "middle"),
         rect(w / 2 - 300 * k, 660 * k, 600 * k, 2 * k, S, op=0.6),
         text(w / 2, 720 * k, "认识伙伴 · 对接资源 · 共同成长", round(25 * k), S, 400, "middle"),
         text(w / 2, h - 60 * k, c["wordmark"] + " · 社群欢迎", round(20 * k), S, 400, "middle", op=0.8)]
    d.append("</svg>")
    return "".join(d)


# ---------- 母版 3：入驻打卡海报 1080 x 1920 ----------
def checkin_poster(c: dict, name: str, date: str, slogan: str, fits: dict) -> str:
    WID, HEI = 1080, 1920
    d = [svg_open(WID, HEI), bg(WID, HEI, P),
         circle(940, 120, 240, A, op=0.12),
         circle(140, 1780, 260, S, op=0.08),
         rect(0, 0, 22, HEI, A),
         wordmark(WID / 2, 150, c, 1.15, W),
         text(WID / 2, 380, "入驻打卡", 84, W, 700, "middle", ls=10),
         text(WID / 2, 450, "ONBOARDING CHECK-IN", 20, S, 400, "middle", ls=4),
         rect(WID / 2 - 200, 500, 400, 5, A),
         text(WID / 2, 600, "欢迎企业", 32, S, 400, "middle"),
         text(WID / 2, 720, name, fits["name"]["size"], A, 700, "middle"),
         text(WID / 2, 830, "正式入驻", 40, W, 500, "middle"),
         rect(190, 920, 700, 250, W, 20, S, 2, 0.06),
         text(WID / 2, 1000, "入驻日期", 26, S, 400, "middle"),
         text(WID / 2, 1080, date, 52, W, 700, "middle"),
         text(WID / 2, 1230, "企业口号", 26, S, 400, "middle"),
         text(WID / 2, 1320, slogan, fits["slogan"]["size"], A, 700, "middle"),
         rect(WID / 2 - 260, 1400, 520, 2, S, op=0.5),
         text(WID / 2, 1500, "从今天起，连接更多可能", 30, W, 400, "middle"),
         rect(0, 1760, WID, 160, "#16203A"),
         wordmark(WID / 2, 1820, c, 1.0, W),
         text(WID / 2, 1890, "底部占位文字标 · 企业名称与口号为变量", 18, S, 400, "middle", op=0.8)]
    d.append("</svg>")
    return "".join(d)


# ---------- 母版 4：会员企业介绍卡 1080 x 1350 ----------
def intro_card(c: dict, name: str, industry: list[str], intro: str,
               needs: list[str], fits: dict) -> str:
    WID, HEI = 1080, 1350
    d = [svg_open(WID, HEI), bg(WID, HEI, "#FDFBF7"),
         rect(0, 0, WID, 300, P),
         circle(1000, 60, 180, A, op=0.12),
         wordmark(WID / 2, 110, c, 1.0, W),
         text(WID / 2, 230, "新会员介绍", 52, W, 700, "middle", ls=6),
         text(WID / 2, 330, "MEMBER INTRODUCTION", 18, A, 500, "middle", ls=4),
         text(WID / 2, 450, name, fits["name"]["size"], P, 700, "middle")]
    # 行业标签
    x = 540 - (len(industry) * 150) / 2
    for tag in industry:
        d += [rect(x, 510, 140, 56, S, 28), text(x + 70, 548, tag, 24, P, 600, "middle")]
        x += 150
    d += [rect(90, 610, 900, 2, S, op=0.8),
          text(540, 690, "一句话介绍", 24, A, 700, "middle")]
    for i, ln in enumerate(wrap_lines(intro, 22)):
        d.append(text(540, 750 + i * 46, ln, fits["intro"]["size"], INK, 500, "middle"))
    d += [text(540, 900, "可对接需求", 24, A, 700, "middle")]
    x = 540 - (len(needs) * 170) / 2
    for tag in needs:
        d += [rect(x, 940, 160, 60, P, 30), text(x + 80, 982, tag, 24, W, 600, "middle")]
        x += 170
    d += [rect(0, 1240, WID, 110, P),
          text(540, 1298, c["wordmark"] + " · 会员资料卡模板", 22, W, 500, "middle"),
          text(540, 1332, "发布前须取得企业书面授权", 18, S, 400, "middle", op=0.9)]
    d.append("</svg>")
    return "".join(d)


def validate_name(name: str, lo: int, hi: int) -> None:
    """企业名称硬闸：超出 lo-hi 字范围直接拒绝，不截断、不生成。"""
    if not (lo <= len(name) <= hi):
        raise ValueError(f"company name length {len(name)} outside [{lo},{hi}]: {name}")


def main() -> None:
    c = json.loads((ROOT / "sources/content.json").read_text(encoding="utf-8"))
    with (ROOT / "sources/companies.csv").open(encoding="utf-8-sig", newline="") as f:
        firms = list(csv.DictReader(f))
    edges = json.loads((ROOT / "sources/edge_names.json").read_text(encoding="utf-8"))
    lo, hi = edges["valid_range"]
    for f in firms:
        validate_name(f["name"], lo, hi)
    for s in edges["samples"]:
        validate_name(s["name"], lo, hi)

    assets = ROOT / "assets"
    for sub in ["masters", "edge", "batch"]:
        (assets / sub).mkdir(parents=True, exist_ok=True)

    plan = Plan()
    # 入群图名称：4 个边界样例 + 5 家企业；两种尺寸
    group_names = [(s["id"], s["name"]) for s in edges["samples"]]
    group_names += [(f"firm_{f['id']}", f["name"]) for f in firms]
    for key, name in group_names:
        plan.add(f"g1080__{key}", name, 820, 92, 30)
        plan.add(f"g800__{key}", name, 610, 70, 24)
    # 打卡海报：名称 + 口号
    for f in firms:
        plan.add(f"poster_name__{f['id']}", f["name"], 900, 96, 34)
        plan.add(f"poster_slogan__{f['id']}", f["slogan"], 900, 62, 26)
    # 介绍卡：名称 + 一句话介绍
    for f in firms:
        plan.add(f"card_name__{f['id']}", f["name"], 900, 80, 30)
        plan.add(f"card_intro__{f['id']}", f["intro"], 860, 36, 22)
    metrics = plan.resolve()

    out: dict = {"font": "Noto Sans SC", "generated_by": "tools/generate.py",
                 "edge": {}, "batch": {}, "masters": {}}

    # 长图
    (assets / "masters/welcome_long.svg").write_text(welcome_long(c, metrics), encoding="utf-8")
    out["masters"]["welcome_long"] = {"width": 1080, "height": 3800,
                                       "checklist": len(c["checklist"]), "faq": len(c["faqs"]),
                                       "services": len(c["services"]), "qr_steps": len(c["qr_steps"])}

    # 入群图边界样例
    for s in edges["samples"]:
        for w in (1080, 800):
            key = f"g{w}__{s['id']}"
            fi = metrics[key]
            p = assets / "edge" / f"{s['id']}_group_{w}.svg"
            p.write_text(group_image(c, s["name"], fi, w, w), encoding="utf-8")
            out["edge"].setdefault(s["id"], {})[f"group_{w}"] = fi
    # 入群图母版（用首家企业示例名）
    for w in (1080, 800):
        fi = metrics[f"g{w}__firm_01"]
        (assets / "masters" / f"group_{w}.svg").write_text(
            group_image(c, firms[0]["name"], fi, w, w), encoding="utf-8")

    # 批量：5 企业 × 打卡海报 + 介绍卡 + 入群图
    for f in firms:
        fid = f["id"]
        poster = checkin_poster(c, f["name"], f["onboarding_date"], f["slogan"],
                                {"name": metrics[f"poster_name__{fid}"],
                                 "slogan": metrics[f"poster_slogan__{fid}"]})
        (assets / "batch" / f"checkin_{fid}.svg").write_text(poster, encoding="utf-8")
        card = intro_card(c, f["name"], f["industry_tags"].split(";"), f["intro"],
                          f["need_tags"].split(";"),
                          {"name": metrics[f"card_name__{fid}"],
                           "intro": metrics[f"card_intro__{fid}"]})
        (assets / "batch" / f"intro_{fid}.svg").write_text(card, encoding="utf-8")
        (assets / "batch" / f"group_1080_{fid}.svg").write_text(
            group_image(c, f["name"], metrics[f"g1080__firm_{fid}"], 1080, 1080), encoding="utf-8")
        out["batch"][fid] = {"name": f["name"],
                             "poster": {"name_fit": metrics[f"poster_name__{fid}"],
                                        "slogan_fit": metrics[f"poster_slogan__{fid}"]},
                             "card": {"name_fit": metrics[f"card_name__{fid}"],
                                      "intro_fit": metrics[f"card_intro__{fid}"]},
                             "group1080_fit": metrics[f"g1080__firm_{fid}"]}
    # 打卡海报/介绍卡母版 = 第 1 家
    f0 = firms[0]
    (assets / "masters/checkin_poster.svg").write_text(
        checkin_poster(c, f0["name"], f0["onboarding_date"], f0["slogan"],
                       {"name": metrics["poster_name__01"], "slogan": metrics["poster_slogan__01"]}),
        encoding="utf-8")
    (assets / "masters/intro_card.svg").write_text(
        intro_card(c, f0["name"], f0["industry_tags"].split(";"), f0["intro"],
                   f0["need_tags"].split(";"),
                   {"name": metrics["card_name__01"], "intro": metrics["card_intro__01"]}),
        encoding="utf-8")

    (ROOT / "evidence").mkdir(exist_ok=True)
    (ROOT / "evidence/metrics.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"svg_count": len(list(assets.rglob("*.svg"))),
                      "edge_samples": len(edges["samples"]), "batch_firms": len(firms),
                      "overflow_count": sum(1 for v in metrics.values() if v["overflow"] == 1),
                      "metrics_file": "evidence/metrics.json"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
