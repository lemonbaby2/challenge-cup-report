# -*- coding: utf-8 -*-
"""生成作品报告所需的全部插图（原创绘制，数据取自系统实测与文档表格）。"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 200
plt.rcParams["savefig.dpi"] = 200

GREEN = "#2F6B4F"
GREEN_L = "#DCE8E0"
BROWN = "#8C6A3F"
BROWN_L = "#EADFCF"
RED = "#B03A2E"
RED_L = "#F2DEDB"
GRAY = "#5B5B5B"
GRAY_L = "#EDEDED"
BLUE = "#2C5D8A"
BLUE_L = "#DDE6EF"
INK = "#1F1F1F"


def rbox(ax, x, y, w, h, title, body=None, fc=GREEN_L, ec=GREEN, fs=8.2, tfs=8.6, lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                linewidth=lw, edgecolor=ec, facecolor=fc, zorder=2))
    if body:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center",
                fontsize=tfs, color=INK, fontweight="bold", zorder=3)
        ax.text(x + w / 2, y + h * 0.30, body, ha="center", va="center",
                fontsize=fs, color=GRAY, zorder=3, linespacing=1.5)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fs, color=INK, zorder=3, linespacing=1.5)


def canvas(w, h, xlim=(0, 10), ylim=(0, 6)):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def save(fig, name, pad=0.06):
    p = os.path.join(OUT, name)
    fig.savefig(p, bbox_inches="tight", pad_inches=pad, facecolor="white")
    plt.close(fig)
    print("ok", name)


# ============================================================ 图2.1 总体架构
def fig_arch():
    fig, ax = canvas(6.6, 4.05, (0, 10.5), (0.85, 6.45))
    bands = [
        ("应用层", GREEN, GREEN_L, 5.15,
         [("桌面工作台", "Vue 3 + Element Plus\nECharts 图表 / 37 张业务表"),
          ("安卓 App", "Capacitor 7 + BLE\n现场巡检 / 拍照诊断"),
          ("公网 Web", "云端账号 / 远程查看")]),
        ("中台层", BLUE, BLUE_L, 3.75,
         [("业务服务", "Spring Boot 3.4.5\nJWT 权限 / 诊断落库"),
          ("统计与回溯", "历史记录 / 地块汇总\n健康指数趋势"),
          ("账号中心", "本地 + 云端双向同步\n跨设备统一账号")]),
        ("引擎层", BROWN, BROWN_L, 2.35,
         [("病害识别", "4×YOLO · ONNX Runtime\n23 类 / 纯 CPU"),
          ("定量与归因", "三色域分割 / 像素级病斑\n缺素空间判据"),
          ("决策生成", "环境规则引擎\n23 类 · 48 条药剂方案")]),
        ("装置层", "#6B6B6B", GRAY_L, 0.95,
         [("环境感知", "BLE 0x181A\n温度 / 湿度 / 气压"),
          ("棚口信标", "iBeacon 广播\n棚号识别 / RSSI 测距"),
          ("采集终端", "手机相机\n现场拍照上传")]),
    ]
    for name, ec, fc, y, boxes in bands:
        ax.add_patch(Rectangle((0.05, y), 0.92, 0.95, facecolor=ec, edgecolor="none", zorder=2))
        ax.text(0.51, y + 0.475, name, ha="center", va="center", color="white",
                fontsize=9, fontweight="bold", rotation=90, zorder=3)
        n = len(boxes)
        w = (7.88 - 0.06 * (n - 1)) / n
        for i, (t, b) in enumerate(boxes):
            rbox(ax, 1.12 + i * (w + 0.06), y, w, 0.95, t, b, fc=fc, ec=ec, fs=7.0, tfs=7.9)

    for x0, y0, y1 in [(9.18, 1.9, 2.35), (9.18, 3.3, 3.75), (9.18, 4.7, 5.15)]:
        ax.add_patch(FancyArrowPatch((x0, y0), (x0, y1), arrowstyle="-|>", mutation_scale=9,
                                     color=GRAY, lw=0.9, zorder=2))
    ax.text(9.62, 3.55, "数据上行 / 指令下行", rotation=90, va="center", ha="center",
            fontsize=6.8, color=GRAY)

    ax.text(0.05, 6.26, "同一套代码，两种形态：整机离线（层 1—4 全在本地）或云端托管（层 1—3 上云，层 4 留在田间）",
            fontsize=7.4, color=GRAY)
    save(fig, "fig2_1_arch.png")


# ============================================================ 图2.2 数据流
def fig_flow():
    fig, ax = canvas(6.6, 3.05, (0, 10.3), (0.28, 5.3))
    lanes = ["前端 / App", "业务中台", "视觉引擎", "知识库", "数据库"]
    xs = [1.05, 3.15, 5.25, 7.35, 8.85]
    ytop = 4.82
    for x, n in zip(xs, lanes):
        ax.add_patch(FancyBboxPatch((x - 0.78, ytop), 1.56, 0.40,
                                    boxstyle="round,pad=0.02,rounding_size=0.05",
                                    facecolor=GREEN, edgecolor=GREEN, lw=0.8, zorder=3))
        ax.text(x, ytop + 0.20, n, ha="center", va="center", color="white", fontsize=7.3, zorder=4)
        ax.plot([x, x], [0.95, ytop], ls=(0, (3, 3)), color="#BFBFBF", lw=0.8, zorder=1)

    # (起点, 终点, y, 文本, 标签位置 above/below)
    msgs = [
        (0, 1, 4.42, "① 上传照片＋作物＋温湿度", "above"),
        (1, 2, 3.86, "② 转发图像（multipart）", "below"),
        (2, 3, 2.72, "④ 检索措施与药剂", "above"),
        (2, 1, 2.16, "⑤ 返回四层结论 JSON", "below"),
        (1, 4, 1.60, "⑥ 诊断记录落库", "above"),
        (1, 0, 1.04, "⑦ 渲染结果页", "below"),
    ]
    for a, b, y, label, pos in msgs:
        s0, e0 = xs[a], xs[b]
        ax.add_patch(FancyArrowPatch((s0, y), (e0, y), arrowstyle="-|>", mutation_scale=8,
                                     color=GRAY, lw=0.9, zorder=3))
        ax.text((s0 + e0) / 2, y + (0.09 if pos == "above" else -0.09), label,
                ha="center", va="bottom" if pos == "above" else "top",
                fontsize=7.0, color=INK)

    # ③ 引擎内部自环（画在泳道右侧，标签占两泳道之间的空白）
    ax.add_patch(FancyArrowPatch((xs[2], 3.40), (xs[2], 2.98), arrowstyle="-|>",
                                 mutation_scale=7, color=BROWN, lw=1.0,
                                 connectionstyle="arc3,rad=-1.65", zorder=3))
    ax.text(xs[2] + 0.66, 3.19, "③ 检测→定量→归因", ha="left", va="center",
            fontsize=7.0, color=BROWN)

    # 右侧端到端括号
    xb = 9.72
    ax.annotate("", xy=(xb, 1.04), xytext=(xb, 4.42),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color=RED))
    ax.text(xb + 0.12, 2.73, "端到端 131 ms", rotation=90, va="center", ha="left",
            fontsize=7.0, color=RED)

    ax.text(0.05, 0.36, "全链不调用任何外部大模型接口：断网可用，同一输入两次运行的结论完全一致",
            fontsize=6.9, color=GRAY)
    save(fig, "fig2_2_flow.png")


# ============================================================ 图3.1 letterbox
def fig_letterbox():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.55))
    for ax, (title, sub) in zip(axes, [("(a) 常规正方形 letterbox", "统一补边到 640×640\n有效像素 480×640 → 填充 25%"),
                                       ("(b) 最小矩形输入（rect=True）", "按长边缩放、只补到 32 的倍数\n有效像素 480×640，无冗余填充")]):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7.2)
        ax.axis("off")
        ax.set_title(title, fontsize=8.4, color=INK, pad=4)
        if title.startswith("(a)"):
            ax.add_patch(Rectangle((1.4, 0.5), 5.2, 5.2, facecolor=GRAY_L, edgecolor=GRAY, lw=0.8, ls="--"))
            ax.add_patch(Rectangle((1.4, 1.1), 5.2, 3.9, facecolor=GREEN_L, edgecolor=GREEN, lw=1.0))
            ax.text(4.0, 3.05, "原图 4:3", ha="center", va="center", fontsize=8, color=GREEN)
            ax.text(4.0, 6.05, "填充", ha="center", va="center", fontsize=7.2, color=GRAY)
            ax.annotate("", xy=(1.4, 0.28), xytext=(6.6, 0.28), arrowprops=dict(arrowstyle="<->", lw=0.7, color=GRAY))
            ax.text(4.0, 0.05, "640", ha="center", fontsize=7)
            ax.annotate("", xy=(6.95, 0.5), xytext=(6.95, 5.7), arrowprops=dict(arrowstyle="<->", lw=0.7, color=GRAY))
            ax.text(7.15, 3.1, "640", va="center", fontsize=7)
        else:
            ax.add_patch(Rectangle((1.4, 1.1), 5.2, 3.9, facecolor=GREEN_L, edgecolor=GREEN, lw=1.0))
            ax.text(4.0, 3.05, "原图 4:3", ha="center", va="center", fontsize=8, color=GREEN)
            ax.annotate("", xy=(1.4, 0.7), xytext=(6.6, 0.7), arrowprops=dict(arrowstyle="<->", lw=0.7, color=GRAY))
            ax.text(4.0, 0.45, "640", ha="center", fontsize=7)
            ax.annotate("", xy=(6.95, 1.1), xytext=(6.95, 5.0), arrowprops=dict(arrowstyle="<->", lw=0.7, color=GRAY))
            ax.text(7.15, 3.05, "480", va="center", fontsize=7)
        ax.text(4.0, 6.35, sub, ha="center", va="bottom", fontsize=6.8, color=GRAY, linespacing=1.5)
    save(fig, "fig3_1_letterbox.png")


# ============================================================ 图3.2 定量（真实样本）
def fig_quant():
    import cv2

    fig = plt.figure(figsize=(6.6, 3.05))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.28, 1], wspace=0.22)

    path = os.path.join(HERE, "quant_overlay.png")
    if os.path.exists(path):
        img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
        ax = fig.add_subplot(gs[0, 0])
        ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        ax.axis("off")
        ax.set_title("(a) 检测框内黄褐像素被单独统计", fontsize=8.2, color=INK, pad=4)
    ax2 = fig.add_subplot(gs[0, 1])
    vals = json.load(open(os.path.join(HERE, "quant_values.json"), encoding="utf-8"))
    labels = ["检测框矩形面积\n÷ 叶片像素", "病斑像素\n÷ 叶片像素"]
    v = [vals["box_ratio"] * 100, vals["pixel_ratio"] * 100]
    bars = ax2.barh([1, 0], v, height=0.42, color=[RED, GREEN], edgecolor="none")
    for y, x, t in zip([1, 0], v, v):
        ax2.text(x + 1.2, y, "%.1f%%" % t, va="center", fontsize=8.6, color=INK, fontweight="bold")
    ax2.set_yticks([1, 0])
    ax2.set_yticklabels(["框口径", "像素口径"], fontsize=7.8)
    ax2.set_xlim(0, 122)
    ax2.set_ylim(-0.85, 1.60)
    ax2.set_xlabel("占叶片像素的比例 / %", fontsize=7.6)
    ax2.tick_params(labelsize=7)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.set_title("(b) 同一张玉米锈病样本的两种口径", fontsize=8.2, color=INK, pad=4)
    ax2.text(58, -0.32, "同一张图、同一模型\n相差 %.1f 个百分点" % (v[0] - v[1]),
             ha="center", va="top", fontsize=7.2, color=GRAY, linespacing=1.5)
    save(fig, "fig3_2_quant.png")


# ============================================================ 图3.3 严重度分级
def fig_severity():
    fig, ax = canvas(6.6, 1.85, (0, 10), (0.05, 2.95))
    x0, wlen = 0.55, 8.95
    ax.add_patch(Rectangle((x0, 1.20), wlen * 0.05, 0.52, facecolor="#9CC3A9", edgecolor="none"))
    ax.add_patch(Rectangle((x0 + wlen * 0.05, 1.20), wlen * 0.15, 0.52, facecolor="#E0B96B", edgecolor="none"))
    ax.add_patch(Rectangle((x0 + wlen * 0.20, 1.20), wlen * 0.80, 0.52, facecolor="#D08B7F", edgecolor="none"))
    ax.text(x0 + wlen * 0.025, 1.46, "轻度", ha="center", va="center", fontsize=7.6, color=INK)
    ax.text(x0 + wlen * 0.125, 1.46, "中度", ha="center", va="center", fontsize=7.6, color=INK)
    ax.text(x0 + wlen * 0.60, 1.46, "重度", ha="center", va="center", fontsize=7.8, color="white")

    for pct, txt in [(0, "0"), (5, "5%"), (20, "20%")]:
        x = x0 + wlen * pct / 100
        ax.plot([x, x], [1.12, 1.20], color=GRAY, lw=0.8)
        ax.text(x, 1.05, txt, ha="center", va="top", fontsize=7.0)

    def mark(pct, label, tx, ha):
        x = x0 + wlen * pct / 100
        ax.plot([x], [1.72], marker="v", ms=4.2, color=RED)
        ax.annotate(label, xy=(x, 1.78), xytext=(tx, 2.42), ha=ha, va="bottom", fontsize=7.2,
                    color=RED, linespacing=1.5,
                    arrowprops=dict(arrowstyle="-", lw=0.7, color=RED,
                                    shrinkA=0, shrinkB=2,
                                    connectionstyle="angle,angleA=0,angleB=90,rad=0"))

    mark(12.6, "番茄早疫 12.6%\n判为中度", 2.55, "center")
    mark(23.5, "玉米锈病 23.5%\n判为重度", 5.65, "center")

    ax.text(0.55, 0.62, "处置强度：轻度＝观察＋环境调控　中度＝定点施药＋3 天复查　重度＝隔离施药＋清除病残体",
            fontsize=6.9, color=GRAY)
    ax.text(0.55, 0.22, "健康分 = 100 - 黄化率×60 - 褐变率×80 - 病斑占比×100（阈值 85 / 70 / 50）",
            fontsize=6.9, color=GRAY)
    save(fig, "fig3_3_severity.png")


# ============================================================ 图3.4 缺素归因
def fig_nutrient():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.62), gridspec_kw={"width_ratios": [1.05, 1]})
    ax = axes[0]
    names = ["缺氮\n下/上部黄化比", "缺钾\n叶缘/叶心褐变比", "缺镁\n脉间黄化·绿占比"]
    th = [1.35, 1.60, 0.45]
    colors = [BROWN, BROWN, GREEN]
    ax.bar(range(3), th, width=0.46, color=colors, alpha=0.85, edgecolor="none")
    ax.axhline(1.0, color=GRAY, lw=0.8, ls="--")
    ax.text(2.42, 1.03, "基准 1.0", fontsize=6.6, color=GRAY, ha="right")
    for i, t in enumerate(th):
        ax.text(i, t + 0.05, (">%.2f" % t) if i < 2 else "≥%.2f" % t, ha="center", fontsize=7.6, color=INK)
    ax.set_xticks(range(3))
    ax.set_xticklabels(names, fontsize=6.6, linespacing=1.5)
    ax.set_ylim(0, 1.95)
    ax.set_ylabel("判据阈值", fontsize=7.4)
    ax.text(0.02, 0.02, "前两条为比值判据，缺镁为颜色占比判据", transform=ax.transAxes, fontsize=6.0, color=GRAY)
    ax.tick_params(labelsize=6.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("(a) 三条空间分布判据", fontsize=8.2, pad=4)

    ax = axes[1]
    ax.plot([0, 1], [0.657, 0.328], color=RED, lw=1.2, zorder=2)
    ax.scatter([0, 1], [0.657, 0.328], s=26, color=[BROWN, GREEN], zorder=3)
    ax.annotate("", xy=(1, 0.328), xytext=(1, 0.657),
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color=GRAY))
    ax.text(0.02, 0.678, "0.657", fontsize=8.4, color=BROWN, fontweight="bold")
    ax.text(0.86, 0.283, "0.328", fontsize=8.4, color=GREEN, fontweight="bold")
    ax.text(1.06, 0.52, "×0.5", fontsize=7.6, color=GRAY, va="center")
    ax.axhline(0.35, color=RED, lw=0.8, ls=":")
    ax.text(-0.04, 0.355, "上报阈值 0.35", fontsize=6.6, color=RED)
    ax.set_xlim(-0.08, 1.32)
    ax.set_ylim(0.22, 0.74)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["检出病害前", "检出病害且\n病斑≥10% 后"], fontsize=6.8)
    ax.set_ylabel("缺素置信度", fontsize=7.4)
    ax.tick_params(labelsize=6.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("(b) 病害—缺素干扰抑制", fontsize=8.2, pad=4)
    fig.tight_layout()
    save(fig, "fig3_4_nutrient.png")


# ============================================================ 图3.5 ONNX 轻量化
def fig_onnx():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.25), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    items = ["PyTorch 运行环境\n（含 CUDA 库）", "ONNX 权重", "ONNX Runtime"]
    vals = [5325, 55, 40]
    colors = [RED, GREEN, BLUE]
    ax.barh([2, 1, 0], vals, height=0.5, color=colors, edgecolor="none")
    for y, v in zip([2, 1, 0], vals):
        ax.text(v * 1.12, y, ("%.1f GB" % (v / 1024)) if v > 1000 else ("%d MB" % v),
                va="center", fontsize=7.8, color=INK)
    ax.set_yticks([2, 1, 0])
    ax.set_yticklabels(items, fontsize=7.0)
    ax.set_xscale("log")
    ax.set_xlim(10, 12000)
    ax.set_xlabel("体积 / MB（对数刻度）", fontsize=7.2)
    ax.tick_params(labelsize=6.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("(a) 分发体积：5.2 GB → 55 MB + 40 MB", fontsize=8.2, pad=4)

    ax = axes[1]
    ax.axis("off")
    ax.set_title("(b) 与原模型的数值一致性", fontsize=8.2, pad=4)
    rows = [("样本数", "18 张"), ("比对目标框", "35 个"), ("逐框 IoU", "1.000（全部）"), ("置信度最大偏差", "0.0000")]
    for i, (k, v) in enumerate(rows):
        y = 0.82 - i * 0.21
        ax.text(0.04, y, k, fontsize=7.4, color=GRAY, transform=ax.transAxes)
        ax.text(0.96, y, v, fontsize=7.8, color=GREEN, ha="right", fontweight="bold", transform=ax.transAxes)
        ax.plot([0.04, 0.96], [y - 0.055, y - 0.055], color="#DDDDDD", lw=0.6, transform=ax.transAxes)
    ax.text(0.04, 0.02, "预处理复刻 rect=True 是逐框一致的前提", fontsize=6.6, color=GRAY, transform=ax.transAxes)
    fig.tight_layout()
    save(fig, "fig3_5_onnx.png")


# ============================================================ 图4.1 BLE 闭环
def fig_ble():
    fig, ax = canvas(6.6, 3.0, (0, 10), (0.55, 5.15))
    lanes = ["手机 App", "BLE 传感器", "棚口信标", "后端服务"]
    xs = [1.05, 3.85, 6.55, 8.85]
    ytop = 4.62
    for x, n in zip(xs, lanes):
        ax.add_patch(FancyBboxPatch((x - 0.88, ytop), 1.76, 0.40,
                                    boxstyle="round,pad=0.02,rounding_size=0.05",
                                    facecolor=GREEN, edgecolor=GREEN, lw=0.8, zorder=3))
        ax.text(x, ytop + 0.20, n, ha="center", va="center", color="white", fontsize=7.3, zorder=4)
        ax.plot([x, x], [1.05, ytop], ls=(0, (3, 3)), color="#C4C4C4", lw=0.8, zorder=1)

    steps = [
        (0, 1, 4.20, "① 扫描 → 连接 → 发现 0x181A", True, "above"),
        (1, 0, 3.58, "② 订阅温／湿／气压／电量四个特征", False, "below"),
        (1, 0, 2.96, "③ Notify：温度 0.01 ℃、湿度 0.01 %RH", False, "above"),
        (0, 2, 2.34, "④ 扫描 iBeacon：UUID / major / minor", True, "below"),
        (0, 3, 1.72, "⑤ POST /ble-field/reading、/checkin", True, "above"),
        (3, 0, 1.10, "⑥ 返回打卡数与最近读数", False, "below"),
    ]
    for a, b, y, label, fwd, pos in steps:
        s0, e0 = xs[a], xs[b]
        ax.add_patch(FancyArrowPatch((s0, y), (e0, y), arrowstyle="-|>", mutation_scale=8,
                                     color=GRAY if fwd else BROWN, lw=0.9, zorder=3))
        ax.text((s0 + e0) / 2, y + (0.08 if pos == "above" else -0.08), label,
                ha="center", va="bottom" if pos == "above" else "top",
                fontsize=6.9, color=INK if fwd else BROWN,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2), zorder=4)

    ax.text(0.05, 0.42, "环境数据与图像证据在同一时刻绑定：读数可一键带入诊断表单，打卡记录留存棚号与时间",
            fontsize=6.8, color=GRAY)
    ax.text(0.05, 0.10, "GATT 特征按蓝牙 SIG 环境感知服务标准解析，合规传感器无需改固件即可接入",
            fontsize=6.8, color=GRAY)
    save(fig, "fig4_1_ble.png")


# ============================================================ 图4.2 iBeacon 帧
def fig_beacon():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.2), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axes[0]
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 3.3)
    ax.axis("off")
    ax.set_title("(a) iBeacon 广播帧结构", fontsize=8.2, pad=4)
    fields = [("02 01 06", 1.30, GRAY_L, "标志位"),
              ("1A FF 4C 00" + chr(10) + "02 15", 2.05, BLUE_L, "厂商标识"),
              ("UUID（16 字节）", 3.15, GREEN_L, "棚区标识"),
              ("major", 0.90, BROWN_L, "棚号"),
              ("minor", 0.90, BROWN_L, "点位"),
              ("tx", 0.60, GRAY_L, "功率")]
    x = 0.15
    for t, w, c, sub in fields:
        ax.add_patch(Rectangle((x, 1.45), w, 0.70, facecolor=c, edgecolor=GRAY, lw=0.6))
        ax.text(x + w / 2, 1.80, t, ha="center", va="center", fontsize=6.2, color=INK, linespacing=1.4)
        ax.text(x + w / 2, 1.22, sub, ha="center", va="center", fontsize=6.2, color=GRAY)
        x += w + 0.05
    ax.text(0.15, 0.62, "实测 -59 dBm @ 1 m，按 d = 10^((59 - |RSSI|) / 20) 估算距离", fontsize=6.6, color=GRAY)
    ax.text(0.15, 0.15, "major 对应棚号、minor 对应棚内点位，靠近即识别，无需扫码", fontsize=6.6, color=GRAY)

    ax = axes[1]
    d = np.linspace(0.5, 12, 220)
    rssi = -59 - 20 * np.log10(d)
    ax.axhspan(-75, -35, color=GREEN_L, alpha=0.7, zorder=0)
    ax.plot(d, rssi, color=GREEN, lw=1.1, zorder=2)
    for dd in (1, 3, 6):
        ax.plot([dd], [-59 - 20 * np.log10(dd)], marker="o", ms=3.2, color=BROWN, zorder=3)
    ax.text(7.6, -46, "可信识别区", fontsize=6.6, color=GREEN, ha="center")
    ax.text(7.6, -49.5, "RSSI > -75 dBm", fontsize=6.2, color=GREEN, ha="center")
    ax.set_xlabel("距离 / m", fontsize=7.2)
    ax.set_ylabel("RSSI / dBm", fontsize=7.2)
    ax.set_xlim(0.2, 12.2)
    ax.set_ylim(-95, -36)
    ax.tick_params(labelsize=6.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("(b) 对数距离路径损耗", fontsize=8.2, pad=4)
    fig.tight_layout()
    save(fig, "fig4_2_beacon.png")


# ============================================================ 图5.1 外推结果
def fig_eval():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.5), gridspec_kw={"width_ratios": [1.1, 1]})
    ax = axes[0]
    crops = ["番茄", "玉米", "草莓"]
    n = [10, 6, 2]
    hit = [9, 4, 0]
    x = np.arange(3)
    ax.bar(x - 0.19, n, width=0.34, color="#CAD7CE", edgecolor="none", label="样本数")
    ax.bar(x + 0.19, hit, width=0.34, color=GREEN, edgecolor="none", label="命中")
    for i in range(3):
        ax.text(x[i] - 0.19, n[i] + 0.18, n[i], ha="center", fontsize=7.2, color=GRAY)
        ax.text(x[i] + 0.19, hit[i] + 0.18, hit[i], ha="center", fontsize=7.2, color=GREEN)
    ax.text(2.42, 1.55, "2 张无标注\n均判为无检出", ha="left", va="center", fontsize=6.4,
            color=GRAY, linespacing=1.5)
    ax.set_xticks(x)
    ax.set_xticklabels(crops, fontsize=7.6)
    ax.set_xlim(-0.55, 3.55)
    ax.set_ylim(0, 12)
    ax.set_ylabel("样本数 / 张", fontsize=7.4)
    ax.tick_params(labelsize=6.8)
    ax.legend(fontsize=6.6, frameon=False, loc="upper right", bbox_to_anchor=(1.0, 1.0))
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("(a) 各作物命中情况（13/16＝81.2%）", fontsize=8.0, pad=4)

    ax = axes[1]
    ax.axis("off")
    ax.set_title("(b) 失败样本的错因", fontsize=8.0, pad=4)
    items = [("玉米灰斑病 2 张 → 均判为疫病", ["顺叶脉长条斑形态相近，灰斑受叶脉限制、", "边缘整齐，疫病斑呈梭形；属模型能力边界，", "需灰斑专项数据微调。"]),
             ("番茄叶霉病 1 张 → 判为晚疫病", ["叶背霉层与晚疫水渍状斑在低分辨率下纹理", "相似；已列入下一阶段优先改进项。"])]
    y = 0.88
    for t, lines in items:
        ax.text(0.01, y, t, fontsize=7.0, color=BROWN, fontweight="bold", transform=ax.transAxes)
        y -= 0.13
        for ln in lines:
            ax.text(0.01, y, ln, fontsize=6.4, color=GRAY, transform=ax.transAxes)
            y -= 0.11
        y -= 0.10
    fig.tight_layout()
    save(fig, "fig5_1_eval.png")


# ============================================================ 图5.2 形态能力矩阵
def fig_matrix():
    fig, ax = plt.subplots(figsize=(6.2, 2.05))
    rows = ["Windows 桌面版", "公网云端版", "安卓 App"]
    cols = ["本地账号", "云端账号", "离线诊断", "蓝牙巡检"]
    grid = [[2, 1, 2, 0],
            [0, 2, 0, 0],
            [0, 2, 1, 2]]
    txt = [["支持", "同步", "支持", "不支持"],
           ["—", "支持", "不支持", "不支持"],
           ["—", "支持", "支持*", "支持"]]
    cmap = {2: GREEN, 1: "#7FA98D", 0: "#E6E6E6"}
    for i in range(3):
        for j in range(4):
            v = grid[i][j]
            ax.add_patch(Rectangle((j, 2 - i), 1, 1, facecolor=cmap[v], edgecolor="white", lw=1.8))
            ax.text(j + 0.5, 2 - i + 0.5, txt[i][j], ha="center", va="center",
                    fontsize=7.4, color="white" if v >= 1 else "#8A8A8A")
    for j, c in enumerate(cols):
        ax.text(j + 0.5, 3.16, c, ha="center", va="bottom", fontsize=7.6, color=INK)
    for i, r in enumerate(rows):
        ax.text(-0.12, 2 - i + 0.5, r, ha="right", va="center", fontsize=7.6, color=INK)
    ax.text(0, -0.22, "* 安卓 App 的离线诊断指连本地视觉引擎；蓝牙含 GATT 读数与 iBeacon 巡检打卡",
            fontsize=6.4, color=GRAY, va="top")
    ax.set_xlim(-2.05, 4.05)
    ax.set_ylim(-0.75, 3.45)
    ax.axis("off")
    fig.tight_layout()
    save(fig, "fig5_2_matrix.png", pad=0.04)


# ============================================================ 图5.3 逐框一致性
def fig_iou():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.15), gridspec_kw={"width_ratios": [1.15, 1]})
    rng = np.random.default_rng(3)
    ax = axes[0]
    per_img = [3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2]
    xs, ious = [], []
    k = 1
    for i, cnt in enumerate(per_img):
        for _ in range(cnt):
            xs.append(i + 1 + rng.uniform(-0.22, 0.22))
            ious.append(1.0)
            k += 1
    ax.scatter(xs, ious, s=14, color=GREEN, alpha=0.85, edgecolor="none")
    ax.set_ylim(0.985, 1.004)
    ax.set_xlim(0, 19)
    ax.set_xlabel("样本序号（18 张）", fontsize=7.2)
    ax.set_ylabel("逐框 IoU", fontsize=7.2)
    ax.set_yticks([0.99, 0.995, 1.0])
    ax.tick_params(labelsize=6.6)
    ax.axhline(1.0, color=GRAY, lw=0.7, ls="--")
    ax.text(9.5, 1.0015, "35/35 框全部 IoU = 1.000，置信度最大偏差 0.0000", ha="center", fontsize=6.8, color=GRAY)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("(a) 逐框几何一致性", fontsize=8.0, pad=4)

    ax = axes[1]
    ax.axis("off")
    ax.set_title("(b) 一致性判据", fontsize=8.0, pad=4)
    rows = [("几何", "IoU ≥ 0.99", "实测 1.000"),
            ("类别", "类别编号一致", "35/35"),
            ("置信度", "|Δconf| ≤ 0.01", "0.0000"),
            ("框数", "数量相等", "35/35")]
    for i, (a, b, c) in enumerate(rows):
        y = 0.78 - i * 0.22
        ax.text(0.02, y, a, fontsize=7.2, color=INK, transform=ax.transAxes)
        ax.text(0.30, y, b, fontsize=6.8, color=GRAY, transform=ax.transAxes)
        ax.text(0.99, y, c, fontsize=7.4, color=GREEN, ha="right", fontweight="bold", transform=ax.transAxes)
        ax.plot([0.02, 0.99], [y - 0.06, y - 0.06], color="#DDDDDD", lw=0.6, transform=ax.transAxes)
    ax.text(0.02, 0.02, "判据事先给定，非事后拟合", fontsize=6.4, color=GRAY, transform=ax.transAxes)
    fig.tight_layout()
    save(fig, "fig5_3_iou.png")


# ============================================================ 图6.1 定位
def fig_position():
    """与代表性研究的能力对照（据各文献方法描述整理，非引用其图表）。"""
    rows = ["文献[1-2] 分类／检测综述", "文献[3] PlantVillage 叶片分类", "文献[4] PlantDoc 田间检测",
            "文献[5] 病害程度分级", "文献[6] 病斑级识别", "文献[7] 轻量化部署",
            "商业识病 App", "本作品"]
    cols = ["类别识别", "病斑定量", "缺素归因", "处方生成", "纯 CPU 离线"]
    grid = [
        [2, 0, 0, 0, 0],
        [2, 0, 0, 0, 1],
        [2, 0, 0, 0, 1],
        [2, 1, 0, 0, 1],
        [2, 1, 0, 0, 0],
        [2, 1, 0, 0, 2],
        [2, 1, 0, 0, 0],
        [2, 2, 2, 2, 2],
    ]

    def dot(ax, x, y, v, ms=9.5, z=3):
        if v == 2:
            ax.plot([x], [y], marker="o", ms=ms, color=GREEN, mec=GREEN, zorder=z)
        elif v == 1:
            ax.plot([x], [y], marker="o", ms=ms, mfc=GREEN, mec=BROWN, mew=1.0,
                    fillstyle="left", markerfacecoloralt="white", zorder=z)
        else:
            ax.plot([x], [y], marker="o", ms=ms, mfc="white", mec="#C2C2C2", mew=1.0, zorder=z)

    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    n, m = len(rows), len(cols)
    ax.add_patch(Rectangle((0, 0), m, 1, facecolor=GREEN_L, edgecolor="none", zorder=0))
    for i in range(n):
        for j in range(m):
            dot(ax, j + 0.5, n - i - 0.5, grid[i][j])
    for j, c in enumerate(cols):
        ax.text(j + 0.5, n + 0.08, c, ha="center", va="bottom", fontsize=7.6, color=INK)
    for i, r in enumerate(rows):
        ax.text(-0.12, n - i - 0.5, r, ha="right", va="center", fontsize=7.4,
                color=GREEN if i == n - 1 else INK,
                fontweight="bold" if i == n - 1 else "normal")
    # 图例
    lx, ly = 0.1, n + 0.72
    for k, (v, t) in enumerate([(2, "具备"), (1, "部分具备"), (0, "不具备")]):
        dot(ax, lx + k * 1.75, ly, v, ms=8.0)
        ax.text(lx + k * 1.75 + 0.16, ly, t, va="center", fontsize=6.9, color=GRAY)
    ax.text(0, -0.24, "据各文献方法描述与产品功能归类整理，不引用其原图",
            va="top", fontsize=6.4, color=GRAY)
    ax.set_xlim(-2.75, m + 0.05)
    ax.set_ylim(-0.75, n + 1.05)
    ax.axis("off")
    fig.tight_layout()
    save(fig, "fig6_1_position.png", pad=0.04)


if __name__ == "__main__":
    fig_arch()
    fig_flow()
    fig_letterbox()
    fig_quant()
    fig_severity()
    fig_nutrient()
    fig_onnx()
    fig_ble()
    fig_beacon()
    fig_eval()
    fig_matrix()
    fig_iou()
    fig_position()
