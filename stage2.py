import cv2
import numpy as np

cam = cv2.VideoCapture(0)
prev = None
total = 0.0
base = None   # 90 degree wali reading
scale = None  # ek movement = kitne degree

while True:
    ok, frame = cam.read()
    if not ok:
        print("Camera nahi khula")
        break

    gray = np.float32(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
    if prev is not None:
        (dx, dy), _ = cv2.phaseCorrelate(prev, gray)
        total += dy
    prev = gray

    if base is None:
        text = "Set 90 deg, press 1"
    elif scale is None:
        text = "Set 110 deg, press 2"
    else:
        text = f"Angle: {90 + (total - base) * scale:.0f} deg"

    cv2.putText(frame, text, (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("LidWave", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("1"):
        base = total
    if key == ord("2") and base is not None and abs(total - base) > 20:
        scale = 20 / (total - base)
    if key == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()