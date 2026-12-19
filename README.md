# 上海外滩 / 陆家嘴夜景 — 单个资产 Blender 建模

参考照片：`ref/ref1..6.jpg`（手机截图，外滩/陆家嘴夜景）
资产拆分：`docs/ASSET-SPLIT.md`（GPT-6.3 Astra, reasoning=high 看图拆分，共 28 个核心单个资产，优先做前 10 个）

## 目录结构

```
ref/                      参考照片 ref1..ref6.jpg
docs/ASSET-SPLIT.md       Astra 看图拆分的资产清单 + 前 10 优先
docs/asset-split.json     拆分结果原始 JSON
blender/common/harness.py 公共渲染/导出 harness
blender/<id>/build_<id>.py  每个资产的程序化建模脚本（Blender 4.5 headless）
blender/<id>/renders/      预览图 PNG、.blend、.glb（生成后）
```

## 重建一个资产

```bash
Blender -b -P blender/01_oriental_pearl/build_01_oriental_pearl.py
```

脚本会输出 `renders/*_front.png`, `*_threeq.png`, `.blend`, `.glb`（默认写入脚本所在目录的 renders/）。

## 建模流程

1. GPT-6.3 Astra (high) 看参考图 → 资产拆分 + 优先级（`docs/ASSET-SPLIT.md`）
2. GPT-6.3 Astra (high) 写每个资产的 bpy 程序化建模脚本（只允许 6.3，其他模型禁用）
3. 在 Mac 上用 Blender 4.5 headless 渲染 front / threeq 预览，逐个资产交给用户审
