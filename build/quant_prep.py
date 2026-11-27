# -*- coding: utf-8 -*-
"""用真实 ONNX 推理生成「病斑像素级定量」插图素材：框口径 vs 像素口径。"""
import json
import os
import sys

import cv2
import numpy as np

REPO = r"E:/现代信息/agri-smart-platform"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "vision"))

import diagnosis_service as ds          # noqa: E402
from onnx_engine import load_onnx       # noqa: E402

SAMPLE = "corn_rust_2.jpg"
# cv2.imread 不支持中文路径，改用 fromfile + imdecode
_p = os.path.join(REPO, "data", "test_samples", SAMPLE)
img = cv2.imdecode(np.fromfile(_p, dtype=np.uint8), cv2.IMREAD_COLOR)
assert img is not None, _p

model = load_onnx("corn_best.onnx")
res = model.predict(img, conf=0.35, verbose=False)[0]
boxes = [(b.xyxy.tolist()[0], b.conf.item(), int(b.cls.item())) for b in res.boxes]
bx = [tuple(map(float, xy)) for xy, _, _ in boxes]

growth = ds.analyze_growth(img, bx)

h, w = img.shape[:2]
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = (hsv[:, :, i].astype(np.int16) for i in range(3))
green = (H >= 35) & (H <= 85) & (S >= 40) & (V >= 40)
yellow = (H >= 20) & (H <= 34) & (S >= 40) & (V >= 60)
brown = (H >= 5) & (H <= 19) & (S >= 40) & (V >= 25)
leaf = green | yellow | brown
leaf_px = max(1, int(leaf.sum()))

boxmask = np.zeros((h, w), np.uint8)
for x1, y1, x2, y2 in bx:
    cv2.rectangle(boxmask, (int(x1), int(y1)), (int(x2), int(y2)), 1, -1)
boxmask = boxmask.astype(bool)
box_ratio = float(boxmask.sum()) / leaf_px                 # 框口径（矩形面积当病斑）
pixel_ratio = float(((yellow | brown) & boxmask).sum()) / leaf_px   # 像素口径

# 可视化：病斑像素半透明红覆盖 + 检测框绿线
out = img.copy()
lesion = (yellow | brown) & boxmask
over = out.copy()
over[lesion] = (60, 60, 235)
out = cv2.addWeighted(over, 0.45, out, 0.55, 0)
for x1, y1, x2, y2 in bx:
    cv2.rectangle(out, (int(x1), int(y1)), (int(x2), int(y2)), (60, 140, 60), 2)

# 缩小到便于排版的宽度
target_w = 760
scale = target_w / out.shape[1]
out = cv2.resize(out, (target_w, int(out.shape[0] * scale)), interpolation=cv2.INTER_AREA)

_dst = os.path.join(HERE, "quant_overlay.png")
_ok, _buf = cv2.imencode(".png", out)   # cv2.imwrite 不支持中文路径
open(_dst, "wb").write(_buf.tobytes())
assert os.path.exists(_dst) and os.path.getsize(_dst) > 10000, "overlay 写入失败"
json.dump({"sample": SAMPLE, "box_ratio": round(box_ratio, 4), "pixel_ratio": round(pixel_ratio, 4),
           "dets": [{"cls": model.names[c], "conf": round(cf, 3)} for _, cf, c in boxes],
           "pages": int(len(growth))},
          open(os.path.join(HERE, "quant_values.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("sample", SAMPLE, img.shape)
print("dets", [(model.names[c], round(cf, 3)) for _, cf, c in boxes])
print("box_ratio  %.4f" % box_ratio)
print("pixel_ratio %.4f" % pixel_ratio)
print("severity per table 3.2:",
      "重度" if pixel_ratio > 0.20 else ("中度" if pixel_ratio > 0.05 else "轻度"))
print("health_score", growth["health_score"], growth["status_cn"])
