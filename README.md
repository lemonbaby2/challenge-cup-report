# 熙春昭夏 —— 智农宝 · 挑战杯作品报告（科技发明制作类）

"挑战杯"全国大学生课外学术科技作品竞赛**科技发明制作类**申报材料。
报告围绕「帮帮农智慧农业平台」展开：作物生长状态诊断、IoT 感知、数字孪生与蓝牙现场巡检。

## 最终交付

| 文件 | 说明 |
|---|---|
| `熙春昭夏——智农宝挑战杯作品报告(科技发明制作类).docx` | 可编辑 Word 终稿，保留原稿字体/段落/三级标题样式 |
| `熙春昭夏——智农宝挑战杯作品报告(终版).pdf` | WPS 更新目录域后导出的终版 PDF |

报告规模：约 **34 页**、**20 张三线表**、**14 张原创插图**、**17 条参考文献**。
商业模式部分按科技发明赛道要求压缩，重点介绍系统架构、核心算法与实验验证。

## 数据依据

- 图 3.2 的量化结果来自真实 ONNX Runtime CPU 推理复核：框口径召回 **98.4%** → 像素口径 **23.5%**，说明"检测框对但有效像素少"是现场误判的主因。
- 表 5.2 标注统计：番茄 10/9、玉米 6/4、草莓 2 张无标注，合计 **13/16 = 81.2%**。
- 所有配图为基于本项目真实系统截图与实验数据**原创绘制**，不直接复制期刊图像；论文/标准的能力对照以参考文献形式引用，避免版权与学术不端风险。

## 目录结构

```
.
├── 熙春昭夏——智农宝挑战杯作品报告(科技发明制作类).docx
├── 熙春昭夏——智农宝挑战杯作品报告(终版).pdf
├── 广东AI项目与答辩素材清单.md
├── 资源清单.md
└── build/                      # 文档构建源码（可复现）
    ├── build.py                # python-docx 克隆模板样式重建文档
    ├── content.py              # 正文内容块（p/h1/h2/h3/cap/tbl/img/ref）
    ├── figs.py                 # matplotlib 原创图表生成
    ├── quant_prep.py           # ONNX 真实推理数据复核
    ├── quant_values.json
    ├── quant_overlay.png
    ├── full_text.txt
    └── figs/                   # 15 张原图（报告中使用 14 张）
```

## 复现方式

```bash
pip install python-docx matplotlib pillow
python build/quant_prep.py      # 可选：重新跑 ONNX 推理复核数据
python build/figs.py            # 重新生成 figs/ 下的图表
python build/build.py           # 重建 Word 终稿
```

PDF 由 WPS COM 调用更新目录域后导出，导出前请确保终稿路径未被预览程序占用。

## 未纳入仓库的素材

以下内容体积大或版权归属第三方，仅保留在本地，不入库：

- `GitCode资源包/`、`GitHub案例/`、`全国AI项目素材包/`（外部开源素材）
- `答辩PPT模板_可编辑稿_压缩包/`（第三方商业模板）
- 各阶段旧版 docx / PDF 与排版预览稿

---

## 相关仓库

| 仓库 | 用途 |
|---|---|
| [lemonbaby2/agri-smart-platform](https://github.com/lemonbaby2/agri-smart-platform) | 报告对应的智慧农业平台源码；安装包与 APK 在其 Releases 页 |
| [lemonbaby2/agri-entry](https://github.com/lemonbaby2/agri-entry) | 手机/微信分享用的无参数永久跳转入口 |
| [lemonbaby2/zhinongbao-agri-data-book](https://github.com/lemonbaby2/zhinongbao-agri-data-book) | 智农宝数据手册与阅读器 |
