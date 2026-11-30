# -*- coding: utf-8 -*-
import statistics
from rapidocr_onnxruntime import RapidOCR

engine = RapidOCR()
out = []

for i in range(1, 8):
    p = f"{i}.png"
    res, _ = engine(p)
    out.append(f"\n########## {p} ##########")
    if not res:
        out.append("(no text detected)")
        continue
    items = []
    for box, text, score in res:
        ys = [pt[1] for pt in box]
        xs = [pt[0] for pt in box]
        items.append({
            "y": sum(ys) / 4.0,
            "x": min(xs),
            "h": max(ys) - min(ys),
            "t": text,
            "s": score,
        })
    med_h = statistics.median([it["h"] for it in items]) or 10
    items.sort(key=lambda d: (d["y"], d["x"]))
    rows = []
    for it in items:
        placed = False
        for row in rows:
            if abs(row["y"] - it["y"]) <= med_h * 0.6:
                row["items"].append(it)
                row["y"] = (row["y"] * (len(row["items"]) - 1) + it["y"]) / len(row["items"])
                placed = True
                break
        if not placed:
            rows.append({"y": it["y"], "items": [it]})
    rows.sort(key=lambda r: r["y"])
    for row in rows:
        row["items"].sort(key=lambda d: d["x"])
        line = "  ".join(it["t"] for it in row["items"])
        out.append(line)

with open("__ocr.txt", "w", encoding="utf-8") as fp:
    fp.write("\n".join(out))
print("done, blocks written")
