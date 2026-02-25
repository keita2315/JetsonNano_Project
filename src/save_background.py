import cv2

CAM_ID = 0
OUT_PATH = "data/background/background.png"

def main():
    cap = cv2.VideoCapture(CAM_ID)
    if not cap.isOpened():
        print("Camera open failed. Try CAM_ID=1 or 2.")
        return

    ret, frame = cap.read()
    if not ret:
        print("Failed to capture frame.")
        cap.release()
        return

    ok = cv2.imwrite(OUT_PATH, frame)
    cap.release()

    if ok:
        print(f"Saved {OUT_PATH}")
    else:
        print("Failed to save background image.")

if __name__ == "__main__":
    main()