import cv2
import json
import os

# ====== 設定ここだけ ======
IMAGE_PATH = "data/background/background.png"
OUTPUT_JSON = "data/roi/roi_4seats.json"   # 6席にするなら roi_6seats.json に
SEATS = ["S1", "S2", "S3", "S4"]           # 6席なら ["S1","S2","S3","S4","S5","S6"]
# ==========================

drawing = False
x0, y0 = -1, -1
current_rect = None
rects = {}  # {"S1":[x1,y1,x2,y2], ...}

def clamp_rect(x1, y1, x2, y2, w, h):
    x1 = max(0, min(x1, w-1))
    x2 = max(0, min(x2, w-1))
    y1 = max(0, min(y1, h-1))
    y2 = max(0, min(y2, h-1))
    return x1, y1, x2, y2

def on_mouse(event, x, y, flags, param):
    global drawing, x0, y0, current_rect
    img_w, img_h = param["w"], param["h"]

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        x0, y0 = x, y
        current_rect = None

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        x1, y1 = x0, y0
        x2, y2 = x, y
        x1, x2 = sorted([x1, x2])
        y1, y2 = sorted([y1, y2])
        x1, y1, x2, y2 = clamp_rect(x1, y1, x2, y2, img_w, img_h)
        current_rect = (x1, y1, x2, y2)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        if current_rect is None:
            return
        x1, y1, x2, y2 = current_rect
        if (x2 - x1) < 10 or (y2 - y1) < 10:
            current_rect = None

def draw_ui(canvas, seat_idx, current_rect):
    for seat, (x1, y1, x2, y2) in rects.items():
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(canvas, seat, (x1 + 5, y1 + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    if current_rect is not None:
        x1, y1, x2, y2 = current_rect
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (0, 0, 255), 2)

    seat_name = SEATS[seat_idx] if seat_idx < len(SEATS) else "(done)"
    cv2.putText(canvas, f"Now: {seat_name}", (10, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(canvas, "Drag mouse to draw ROI", (10, 56),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(canvas, "[Enter]=save seat  [u]=undo  [s]=save json  [q]=quit",
                (10, 82),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

def main():
    global current_rect

    if not os.path.exists(IMAGE_PATH):
        print(f"Image not found: {IMAGE_PATH}")
        return

    img = cv2.imread(IMAGE_PATH)
    if img is None:
        print("Failed to read image.")
        return

    h, w = img.shape[:2]
    win = "ROI Tool"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(win, on_mouse, {"w": w, "h": h})

    seat_idx = 0

    while True:
        canvas = img.copy()
        draw_ui(canvas, seat_idx, current_rect)
        cv2.imshow(win, canvas)

        key = cv2.waitKey(20) & 0xFF

        if key == ord('q'):
            break

        if key == ord('u'):
            if seat_idx > 0:
                seat_idx -= 1
                last = SEATS[seat_idx]
                rects.pop(last, None)
                current_rect = None
            continue

        if key == ord('s'):
            with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
                json.dump(rects, f, indent=2, ensure_ascii=False)
            print(f"Saved: {OUTPUT_JSON} ({len(rects)} seats)")
            continue

        if key in (10, 13):  # Enter
            if seat_idx >= len(SEATS):
                continue
            if current_rect is None:
                print("Draw ROI first.")
                continue
            seat = SEATS[seat_idx]
            rects[seat] = list(current_rect)
            print(f"[OK] {seat} = {rects[seat]}")
            seat_idx += 1
            current_rect = None

            if seat_idx >= len(SEATS):
                with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
                    json.dump(rects, f, indent=2, ensure_ascii=False)
                print(f"All seats done. Saved: {OUTPUT_JSON}")
                print("Press q to quit.")
            continue

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()