# 新会员线上欢迎包 · 使用说明

## 1. 物料清单

| 物料 | 画布 | 母版文件 | 用途 |
|---|---|---|---|
| 电子欢迎长图 | 1080 × 3800 px | assets/masters/png/welcome_long.png | 会员端消息首日推送；含欢迎语、4 类服务、6 项行动清单、二维码占位与 3 步、5 条 FAQ |
| 入群欢迎图（大） | 1080 × 1080 px | assets/masters/png/group_1080.png | 社群欢迎新会员，含企业名称变量 |
| 入群欢迎图（小） | 800 × 800 px | assets/masters/png/group_800.png | 社群头像旁小图场景 |
| 入驻打卡海报 | 1080 × 1920 px | assets/masters/png/checkin_poster.png | 竖版海报，供会员自愿分享 |
| 会员企业介绍卡 | 1080 × 1350 px | assets/masters/png/intro_card.png | 「新会员介绍」栏目素材 |

可编辑源文件为同目录 `.svg`（纯文本矢量，可直接用浏览器或任意矢量编辑器打开编辑），
变量集中在 `sources/`，渲染逻辑在 `tools/generate.py`。

## 2. 变量字段与约束

| 物料 | 变量字段 | 约束 |
|---|---|---|
| 入群欢迎图 | 企业名称 | 4–20 字，超长自动降字号，不溢出；>20 字在生成阶段拒绝 |
| 入驻打卡海报 | 企业名称、入驻日期、企业口号 | 口号 ≤ 16 字 |
| 会员企业介绍卡 | 企业名称、行业标签、一句话介绍、可对接需求标签 | 行业标签 ≤ 3 个，一句话介绍 ≤ 30 字，需求标签 ≤ 3 个 |

## 3. 批量生成（表格驱动）

1. 编辑 `sources/companies.csv`：每行一家企业，列为 id、name、industry_tags、intro、need_tags、slogan、onboarding_date。
   多标签用半角分号 `;` 分隔。
2. 运行 `python tools/generate.py`，生成全部可编辑 SVG 与字宽收敛记录 `evidence/metrics.json`。
3. 按第 5 节渲染 PNG。输出位于 `assets/batch/`，每家企业 1 张打卡海报 + 1 张介绍卡 + 1 张入群欢迎图。
4. 本次示例给出 5 家虚构企业（`sources/companies.csv`），即 5 张海报 + 5 张介绍卡。

## 4. 二维码占位替换

长图中的二维码图形为明确标注的占位图形（"二维码占位"），上线前须替换为真实会员端二维码，
替换后保持留白边（quiet zone）不少于二维码边长的 1/8。

## 5. 发布前必读：书面授权规则

**发布会员企业介绍卡前，必须取得该企业的书面授权。**
未取得书面授权不得发布；授权范围是逐企业、逐次发布独立生效，入驻行为本身不构成授权。
入群欢迎图、打卡海报由会员自愿分享，不替代介绍卡的书面授权要求。

## 6. 渲染命令

```bash
python tools/generate.py
# PNG 渲染：对每张 SVG 执行（本机 Edge/Chrome，输出 1:1 像素）
python tools/render.py --svg <svg路径> --out <png路径> --scale 1
```

## 7. 数据与保密

本包所有企业名称、行业标签、口号、日期均为虚构示例，不含真实个人或企业信息，
不含客户名称。字体为可商用开源中文黑体（Noto Sans SC，SIL Open Font License 1.1）。
