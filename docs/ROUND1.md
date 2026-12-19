# Round 1 — 前 10 个核心资产 v1 基线

- 看图拆分 + 脚本生成：GPT-6.3 Astra (reasoning=high)，全程只用 6.3
- 渲染：Mac / Blender 4.5.3 LTS headless / Cycles 48 samples / 760×1140，视图 front + threeq
- 每个资产目录：`blender/<id>/build_<id>.py` + `blender/<id>/renders/`（2 PNG + .blend + .glb）
- 总览图：`docs/contact_sheet_round1.jpg`

| # | 资产 | 目录 | 对象数 | 三角面 | 尺寸 (X×Y×Z m) | 渲染文件前缀 |
|---|---|---|---|---|---|---|
| 1 | 东方明珠广播电视塔 | 01_oriental_pearl | 35 | 35,208 | 114.97×98.97×507.28 | oriental_pearl_tower |
| 2 | 上海中心大厦 | 02_shanghai_tower | 5 | 37,992 | 138.05×137.38×632.00 | shanghai_tower |
| 3 | 上海环球金融中心 | 03_swfc | 18 | 27,754 | 73.58×71.99×492.00 | shanghai_world_financial_center |
| 4 | 金茂大厦 | 04_jinmao | 14 | 33,972 | 72.16×72.16×420.50 | jin_mao_tower |
| 5 | 国金中心双塔 A | 05_ifc_tower_a | 13 | 30,600 | 59.36×52.28×259.90 | shanghai_ifc_tower_a |
| 6 | 国金中心双塔 B | 06_ifc_tower_b | 13 | 37,346 | 62.35×52.18×256.00 | shanghai_ifc_tower_b |
| 7 | 金色穹顶阶梯双翼大厦 | 07_golden_dome_tower | 12 | 32,936 | 79.46×49.80×163.20 | golden_dome_stepped_wing_tower |
| 8 | 上海国际会议中心 | 08_convention_center | 19 | 35,618 | 224.00×87.88×56.15 | shanghai_international_convention_center |
| 9 | 震旦国际大楼 | 09_aurora_plaza | 25 | 38,552 | 56.92×36.54×185.00 | aurora_plaza |
| 10 | 蓝绿穹冠深色玻璃塔楼 | 10_turquoise_crown_tower | 18 | 30,162 | 41.64×40.38×152.35 | turquoise_crown_dark_glass_tower |

## 重建
```
Blender -b -P blender/<id>/build_<id>.py
```
（脚本按自身所在目录定位 `../common/harness.py` 和 `renders/` 输出目录，可在任意机器重建）

## 状态
- 全部 10 个 v1 基线已渲染成功（20 张 PNG、10 个 .blend、10 个 .glb）
- 待用户审图后按资产做下一轮迭代（形体重建、比例、材质/灯光细节）
