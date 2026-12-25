import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

options = vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_landmarker.task"),
    num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)
cam = cv2.VideoCapture(0)

while True:
    ok, frame = cam.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))

    text = "Haath dikhao"
    if result.hand_landmarks:
        h, w = frame.shape[:2]
        p = result.hand_landmarks[0]
        for point in p:
            cv2.circle(frame, (int(point.x * w), int(point.y * h)), 5, (0, 255, 0), -1)

        def dist(i):
            return ((p[i].x - p[0].x) * w) ** 2 + ((p[i].y - p[0].y) * h) ** 2

        fingers = sum(dist(tip) > dist(tip - 2) for tip in (8, 12, 16, 20))
        text = f"Ungliyan: {fingers}"

    cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("Hand", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()