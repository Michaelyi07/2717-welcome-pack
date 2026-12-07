# New Member Online Welcome Pack

新会员线上欢迎包：电子欢迎长图、双尺寸入群欢迎图、入驻打卡海报、会员企业介绍卡，
含 5 家虚构企业批量示例、可编辑源文件、使用说明与逐条验收记录。
全部内容虚构；无真实个人或企业信息；不含客户名称。

## What is inside

| Path | Content |
|---|---|
| `assets/masters/welcome_long.svg` / `png` | 电子欢迎长图母版，1080 × 3800 px（在 3000–4000 区间） |
| `assets/masters/group_1080.svg` / `png` | 入群欢迎图母版，1080 × 1080 px |
| `assets/masters/group_800.svg` / `png` | 入群欢迎图母版，800 × 800 px |
| `assets/masters/checkin_poster.svg` / `png` | 入驻打卡海报母版，1080 × 1920 px |
| `assets/masters/intro_card.svg` / `png` | 会员企业介绍卡母版，1080 × 1350 px |
| `assets/edge/` | 4 字与 20 字企业名称边界样例（中英各一组 × 两种尺寸） |
| `assets/batch/` | 5 家虚构企业批量示例：5 海报 + 5 介绍卡 + 5 入群图 |
| `sources/content.json` | 欢迎语、4 类服务、6 项行动清单、3 步、5 条 FAQ、配色 |
| `sources/companies.csv` | 5 家企业变量表（批量生成输入） |
| `sources/edge_names.json` | 名称边界样例与 4–20 字范围 |
| `tools/generate.py` | 母版/批量 SVG 生成器（含名称长度硬闸） |
| `tools/measure.py` | 浏览器 getBBox 真实字宽测量与自适应字号 |
| `tools/render.py` | SVG→PNG 1:1 渲染器（PNG IHDR 尺寸校验） |
| `tools/verify_gates.py` | 4 条验收标准逐条机械闸 |
| `docs/usage_guide.md` | 使用说明，含发布前书面授权规则 |
| `evidence/metrics.json` | 字宽实测与字号收敛记录 |
| `evidence/gates_raw.txt` | 机械闸真实运行输出 |
| `verification_log.md` | 环境、命令与原始输出汇总 |

## 集成点（stub 对接点）

本单无依赖接口，未使用 API 桩。二维码为明确标注的占位图形；上线时替换为真实会员端二维码。

## 口径说明

- 长图高度取 3800 px（订单要求 3000–4000 px 区间内），为 FAQ 区留出无重叠行距。
- 企业名称「字」按 Unicode 字符数计；4–20 字范围由生成器硬闸拒绝越界，不截断。
- 自适应字号按真实渲染 getBBox 收敛，保证所有样例在给定框宽内不溢出。
- 占位文字标按订单基础规范使用「会员空间平台」+ 英文副标，不指向任何真实客户。
- 字体 Noto Sans SC 为可商用开源中文黑体（SIL Open Font License 1.1）。

## Running

```bash
# 环境：Python 3.11+（本机实测 3.13.14），Edge/Chrome headless
python tools/generate.py
python tools/render.py --svg assets/masters/welcome_long.svg \
  --out assets/masters/png/welcome_long.png --scale 1
python tools/verify_gates.py
```

批量渲染全部 SVG：遍历 assets 目录下 masters、edge、batch 三个子目录中的 SVG 文件，调用 `tools/render.py`，输出同名 PNG 到各自子目录的 png 文件夹。
