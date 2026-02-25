import cv2
import json
import numpy as np
import time
import csv
import os

# ====== 設定 ======
CAM_ID = 0
ROI_JSON = "data/roi/roi_4seats.json"         # 6席なら roi_6seats.json
BG_PATH = "data/background/background.png"

DIFF_THRESHOLD = 30           # 背景差分→二値化のしきい値（大きいほど鈍感）
OCCUPANCY_THRESHOLD = 0.25    # ROI内の白画素割合（大きいほど厳しい）

SAVE_CSV = True
CSV_PATH = "out/log.csv"
# ==================

def load_rois(path):
    with open(path, "r", encoding="utf-8") as f:
        rois = json.load(f)
    # S1,S2,... の順にする（見やすさ）
    keys = sorted(rois.keys(), key=lambda s: int(s[1:]))
    return {k: [int(v[0]), int(v[1]), int(v[2]), int(v[3])] for k, v in ((k, rois[k]) for k in keys)}

def main():
    os.makedirs("out", exist_ok=True)

    bg = cv2.imread(BG_PATH)
    if bg is None:
        print("background image not found:", BG_PATH)
        return
    bg_gray = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)

    rois = load_rois(ROI_JSON)
    seats = list(rois.keys())

    cap = cv2.VideoCapture(CAM_ID)
    if not cap.isOpened():
        print("Camera open failed. Try CAM_ID=1 or 2.")
        return

    cv2.namedWindow("Seat Monitor", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Seat Monitor", 1280, 720)  # 好きに変更OK

    if SAVE_CSV:
        new_file = not os.path.exists(CSV_PATH)
        fcsv = open(CSV_PATH, "a", newline="")
        writer = csv.writer(fcsv)
        if new_file:
            writer.writerow(["timestamp"] + [f"{s}_occ" for s in seats] + [f"{s}_ratio" for s in seats] + ["occupied_total"])

    t_prev = time.time()
    fps = 0.0

    print("Press 'q' to quit / 'b' to recapture background")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        diff_full = cv2.absdiff(bg_gray, gray)

        occ_flags = {}
        ratios = {}
        occupied_total = 0

        for seat, (x1, y1, x2, y2) in rois.items():
            roi = diff_full[y1:y2, x1:x2]

            # 二値化
            _, bin_img = cv2.threshold(roi, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)

            # ノイズ除去（拾いすぎる場合に効く）
            kernel = np.ones((3, 3), np.uint8)
            bin_img = cv2.morphologyEx(bin_img, cv2.MORPH_OPEN, kernel, iterations=1)

            ratio = float(np.count_nonzero(bin_img)) / float(bin_img.size)
            occupied = ratio >= OCCUPANCY_THRESHOLD

            occ_flags[seat] = int(occupied)
            ratios[seat] = ratio
            if occupied:
                occupied_total += 1
                color = (0, 0, 255)
                label = "OCC"
            else:
                color = (0, 255, 0)
                label = "EMP"

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"{seat}:{label} {ratio:.2f}", (x1, max(20, y1 - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)

        # FPS
        t_now = time.time()
        dt = t_now - t_prev
        if dt > 0:
            fps = 0.9 * fps + 0.1 * (1.0 / dt) if fps > 0 else (1.0 / dt)
        t_prev = t_now

        cv2.putText(frame, f"Occupied: {occupied_total}/{len(seats)}  FPS:{fps:.1f}",
                    (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)

        cv2.imshow("Seat Monitor", frame)

        if SAVE_CSV:
            ts = time.time()
            row = [ts] + [occ_flags[s] for s in seats] + [f"{ratios[s]:.6f}" for s in seats] + [occupied_total]
            writer.writerow(row)
            fcsv.flush()

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

        # 背景の再取得（空席状態で押す）
        if key == ord('b'):
            bg_gray = gray.copy()
            cv2.imwrite(BG_PATH, frame)
            print("Background updated and saved.")

    cap.release()
    cv2.destroyAllWindows()
    if SAVE_CSV:
        fcsv.close()

if __name__ == "__main__":
    main()