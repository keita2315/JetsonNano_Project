import os
import json
from pathlib import Path
import cv2
import numpy as np
import pandas as pd

# ===== 設定 =====
BACKGROUND_PATH = "data/background/background.png"
TEST_DIR = "data/test"
ROI_JSON = "data/roi/roi_4seats.json"   # 6席なら変更
LABELS_CSV = "labels.csv"               # filename,S1.. の形式

DIFF_THRESHOLD = 30
OCCUPANCY_THRESHOLD = 0.25

OUT_DIR = "out"
OUT_PRED_CSV = "out/predictions.csv"
SAVE_VIS = True
VIS_DIR = "out/vis"
# ===============

def load_gray(path: str) -> np.ndarray:
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(path)
    return img

def main():
    Path(OUT_DIR).mkdir(parents=True, exist_ok=True)
    if SAVE_VIS:
        Path(VIS_DIR).mkdir(parents=True, exist_ok=True)

    rois = json.loads(Path(ROI_JSON).read_text(encoding="utf-8"))
    seat_ids = sorted(rois.keys(), key=lambda s: int(s[1:]))

    bg_gray = load_gray(BACKGROUND_PATH)
    H, W = bg_gray.shape[:2]

    df = pd.read_csv(LABELS_CSV)

    rows = []
    correct_per = {s: 0 for s in seat_ids}
    total_per = {s: 0 for s in seat_ids}
    correct_all = 0
    total_images = 0

    for _, row in df.iterrows():
        fname = str(row["filename"])
        img_path = os.path.join(TEST_DIR, fname)
        cur = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if cur is None:
            continue

        cur = cv2.resize(cur, (W, H))
        diff = cv2.absdiff(bg_gray, cur)
        _, mask = cv2.threshold(diff, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)

        pred = {}
        ratio_map = {}
        all_ok = True

        for sid in seat_ids:
            x1, y1, x2, y2 = map(int, rois[sid])
            roi_mask = mask[y1:y2, x1:x2]
            ratio = float(np.count_nonzero(roi_mask == 255)) / float(roi_mask.size)
            ratio_map[sid] = ratio
            pred[sid] = 1 if ratio >= OCCUPANCY_THRESHOLD else 0

            gt = int(row[sid])
            total_per[sid] += 1
            if pred[sid] == gt:
                correct_per[sid] += 1
            else:
                all_ok = False

        total_images += 1
        if all_ok:
            correct_all += 1

        out_row = {"filename": fname, "all_correct": int(all_ok)}
        for sid in seat_ids:
            out_row[f"gt_{sid}"] = int(row[sid])
            out_row[f"pred_{sid}"] = int(pred[sid])
            out_row[f"ratio_{sid}"] = float(ratio_map[sid])
        rows.append(out_row)

        if SAVE_VIS:
            bgr = cv2.imread(img_path)
            bgr = cv2.resize(bgr, (W, H))
            for sid in seat_ids:
                x1, y1, x2, y2 = map(int, rois[sid])
                on = pred[sid] == 1
                color = (0, 0, 255) if on else (0, 255, 0)
                cv2.rectangle(bgr, (x1, y1), (x2, y2), color, 2)
                cv2.putText(bgr, f"{sid}:{'ON' if on else 'OFF'} {ratio_map[sid]:.2f}",
                            (x1 + 5, y1 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            cv2.imwrite(os.path.join(VIS_DIR, fname), bgr)

    pd.DataFrame(rows).to_csv(OUT_PRED_CSV, index=False, encoding="utf-8-sig")

    print("=== Seat-wise Accuracy ===")
    for sid in seat_ids:
        acc = (correct_per[sid] / total_per[sid] * 100.0) if total_per[sid] > 0 else 0.0
        print(f"{sid}: {correct_per[sid]}/{total_per[sid]} ({acc:.1f}%)")

    img_acc = (correct_all / total_images * 100.0) if total_images > 0 else 0.0
    print("=== Image-wise Accuracy (all seats correct) ===")
    print(f"{correct_all}/{total_images} ({img_acc:.1f}%)")
    print("Saved:", OUT_PRED_CSV)
    if SAVE_VIS:
        print("Saved visuals:", VIS_DIR)

if __name__ == "__main__":
    main()