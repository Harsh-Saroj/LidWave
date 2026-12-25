import cv2
import numpy as np

cam = cv2.VideoCapture(0)
prev = None
total = 0.0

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

    cv2.putText(frame, f"Movement: {total:.0f}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("LidWave", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("r"):
        total = 0.0
    if key == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()