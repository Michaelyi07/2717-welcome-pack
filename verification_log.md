# Verification Log — New Member Online Welcome Pack

## 环境与版本（本机实测，交付当日 2026-12-07）

- OS：Windows（win32），shell bash
- Python：3.13.14（64-bit MSC v.1944），托管运行时（版本以 `python -V` 实测）
- 浏览器：Microsoft Edge headless（字宽实测与 SVG 渲染），无第三方图像库
- 字体：Noto Sans SC（已装于系统字体目录），可商用开源中文黑体（SIL OFL 1.1）
- 校验器：`tools/verify_gates.py`（Python 标准库，零网络调用）

## 命令与原始输出

### 1. 生成可编辑母版与批量示例

```
$ python tools/generate.py
{"svg_count": 28, "edge_samples": 4, "batch_firms": 5, "overflow_count": 0, "metrics_file": "evidence/metrics.json"}
```

### 2. 渲染 PNG（逐张 SVG 调用 tools/render.py，scale=1；PNG IHDR 校验画布×scale）

```
$ python tools/render.py --svg assets/masters/welcome_long.svg --out assets/masters/png/welcome_long.png --scale 1
{"svg": "<repo-root>/assets/masters/welcome_long.svg", "out": "<repo-root>/assets/masters/png/welcome_long.png", "canvas": [1080, 3800], "png": [1080, 3800], "scale": 1, "seconds": 3.9}
```

主母版实测尺寸（读取 PNG IHDR 字节）：

```
assets/masters/png/welcome_long.png (1080, 3800)
assets/masters/png/group_1080.png (1080, 1080)
assets/masters/png/group_800.png (800, 800)
assets/masters/png/checkin_poster.png (1080, 1920)
assets/masters/png/intro_card.png (1080, 1350)
```

批量 28 张 PNG 全部通过 IHDR 尺寸校验；边界样例 4 字/20 字（中英各一组）× 两尺寸均渲染成功。

### 3. 四道机械闸（真实输出，原样存于 evidence/gates_raw.txt）

```
$ python tools/verify_gates.py
PASS G1 长图宽度=1080 | width=1080
PASS G1 长图高度在 3000-4000 | height=3800
PASS G1 行动清单恰好 6 项 | count=6
PASS G1 FAQ 恰好 5 条 | count=5
PASS G1 服务类别恰好 4 类 | count=4
PASS G1 二维码使用步骤恰好 3 步 | count=3
PASS G1 6 项清单逐条进入母版 SVG | missing=[]
PASS G1 5 条 FAQ 逐条进入母版 SVG | missing=[]
PASS G1 母版含二维码占位与 3 步 | steps=3
PASS G2 name_4cjk 长度在 4-20 | len=4 name=云帆科技
PASS G2 name_20cjk 长度在 4-20 | len=20 name=北辰星海数字科技集团有限公司华东二分公司
PASS G2 name_4latin 长度在 4-20 | len=4 name=Acme
PASS G2 name_20latin 长度在 4-20 | len=20 name=NorthwindsTradingLtd
PASS G2 存在 4 字样例
PASS G2 存在 20 字样例
PASS G2 4/20 字样例在两种尺寸均无溢出 | overflow=[]
PASS G2 5 家企业名称无溢出 | overflow=[]
PASS G2 >20 字样例被拒绝（反向断言） | len=21 range=4-20
PASS G2 >20 字被生成器硬拒绝（反向断言） | sample_len=21
PASS G2 超范围名称不在交付数据中 | firms=5
PASS G3 企业表恰好 5 家 | firms=5
PASS G3 5 海报 + 5 介绍卡尺寸/变量逐条通过 | issues=[]
PASS G3 批量入群图 5 张齐全
PASS G4 使用说明含发布前书面授权规则 | missing=[]
PASS G4 介绍卡母版含书面授权提示

RESULT: PASS (all gates)
```

退出码：0。

## 说明

- 上面渲染输出中的本机绝对路径按脱敏规则替换为 `<repo-root>`（数字、耗时与尺寸保持原值）。
- 字宽非估算：`tools/measure.py` 用 Edge headless `getBBox()` 对每个候选字号实测，收敛出最大不溢出字号，记录于 `evidence/metrics.json`。
- 闸口为机制级：G1 从内容源计数并逐条核对 SVG 文本节点；G2 用真实 bbox 宽度与反向拒绝断言；G3 逐张 PNG 读 IHDR 并核对变量文本；G4 fail-closed 关键词扫描。
- 全部数据虚构；交付物不含真实个人/企业信息，不含客户名称。
