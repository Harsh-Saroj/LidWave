import cv2
import numpy as np
import sounddevice as sd
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

RATE = 44100
SA = 196.0
NOTES = [SA * 2 ** (n / 12) for n in [0, 2, 4, 7, 9, 12, 14, 16]]
freq, volume, level, phase, age = SA, 0.0, 0.0, 0.0, 0.0
sitar = False

def audio(out, frames, time, status):
    global level, phase, age
    p = phase + 2 * np.pi * freq * np.arange(1, frames + 1) / RATE
    phase = p[-1]
    t = age + np.arange(frames) / RATE
    age += frames / RATE
    if sitar:  # baar-baar chhedne wali awaaz
        wave = sum(np.sin(n * p) / n for n in range(1, 8)) * np.exp(-4 * (t % 0.6))
    else:      # bansuri
        wave = np.sin(p) + 0.25 * np.sin(2 * p)
    v = np.linspace(level, volume, frames)
    level = volume
    out[:, 0] = 0.15 * v * wave

detector = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_landmarker.task"), num_hands=1))
orb = cv2.ORB_create(1000)
matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

def shift(ref, cur):
    if ref[1] is None or cur[1] is None:
        return 0, 0.0
    m = matcher.match(ref[1], cur[1])
    if len(m) < 10:
        return 0, 0.0
    d = np.array([np.subtract(cur[0][x.trainIdx].pt, ref[0][x.queryIdx].pt) for x in m])
    good = d[np.all(np.abs(d - np.median(d, axis=0)) < 20, axis=1)]
    if len(good) < 10:
        return 0, 0.0
    return len(good), float(np.median(good[:, 1]))

cam = cv2.VideoCapture(0)
ref90 = ref110 = k = None
angle = 90.0
msg = "Set 90 deg, press 1"

with sd.OutputStream(samplerate=RATE, channels=1, callback=audio):
    while True:
        ok, frame = cam.read()
        if not ok:
            break
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hands = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).hand_landmarks
        mask = np.full((h, w), 255, np.uint8)
        fingers, height = 0, 0.0
        if hands:
            p = hands[0]
            xy = np.array([(q.x * w, q.y * h) for q in p], np.float32)
            x, y, bw, bh = cv2.boundingRect(xy)
            mask[max(y - 40, 0):max(y + bh + 40, 0), max(x - 40, 0):max(x + bw + 40, 0)] = 0
            dist = np.linalg.norm(xy - xy[0], axis=1)
            fingers = sum(dist[i] > dist[i - 2] for i in (8, 12, 16, 20))
            height = float(np.clip(1 - p[9].y, 0.1, 1))
            if fingers == 2:
                sitar = True
            elif fingers == 4:
                sitar = False

        cur = orb.detectAndCompute(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), mask)
        if k is not None:
            count, dy, base = max((*shift(r, cur), a) for r, a in ((ref90, 90), (ref110, 110)))
            if count:
                angle = 0.7 * angle + 0.3 * (base + dy * k)
                freq = NOTES[int(np.clip((angle - 70) / 60 * 8, 0, 7))]
                msg = f"Angle: {angle:.0f}  {'Sitar' if sitar else 'Bansuri'}"
            else:
                msg = "Tracking lost"
            volume = height if fingers and count else 0.0

        view = cv2.flip(frame, 1)
        cv2.putText(view, msg, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("LidWave Air Studio", view)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("1"):
            ref90, k, volume = cur, None, 0.0
            msg = "Set 110 deg, press 2"
        if key == ord("2") and ref90 is not None:
            count, dy = shift(ref90, cur)
            if count and abs(dy) > 20:
                ref110, k = cur, 20 / dy
        if key == ord("q"):
            break

cam.release()
cv2.destroyAllWindows()