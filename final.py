import json, math, threading, time
from urllib.request import urlopen
import cv2
import numpy as np
import sounddevice as sd
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

URL = "http://192.168.1.5:8080"  # apne phone wala address

RATE = 44100
NOTES = [196.0 * 2 ** (n / 12) for n in [0, 2, 4, 7, 9, 12, 14, 16]]
angle, freq, volume, level, phase, age = 90.0, 196.0, 0.0, 0.0, 0.0, 0.0
sitar = linked = False

def read_phone():
    global angle, linked
    while True:
        try:
            data = json.load(urlopen(URL + "/get?accY&accZ", timeout=3))["buffer"]
            y, z = data["accY"]["buffer"][-1], data["accZ"]["buffer"][-1]
            angle = 0.7 * angle + 0.3 * (90 + math.degrees(math.atan2(z, y)))
            linked = True
        except Exception:
            linked = False
        time.sleep(0.05)

def audio(out, frames, t_info, status):
    global level, phase, age
    p = phase + 2 * np.pi * freq * np.arange(1, frames + 1) / RATE
    phase = p[-1]
    t = age + np.arange(frames) / RATE
    age += frames / RATE
    if sitar:
        wave = sum(np.sin(n * p) / n for n in range(1, 8)) * np.exp(-4 * (t % 0.6))
    else:
        wave = np.sin(p) + 0.25 * np.sin(2 * p)
    v = np.linspace(level, volume, frames)
    level = volume
    out[:, 0] = 0.15 * v * wave

detector = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_landmarker.task"), num_hands=1))
threading.Thread(target=read_phone, daemon=True).start()
cam = cv2.VideoCapture(0)

with sd.OutputStream(samplerate=RATE, channels=1, callback=audio):
    while True:
        ok, frame = cam.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hands = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).hand_landmarks
        freq = NOTES[int(np.clip((angle - 70) / 60 * 8, 0, 7))]
        fingers, height = 0, 0.0
        if hands:
            p = hands[0]
            h, w = frame.shape[:2]
            def dist(i):
                return ((p[i].x - p[0].x) * w) ** 2 + ((p[i].y - p[0].y) * h) ** 2
            fingers = sum(dist(i) > dist(i - 2) for i in (8, 12, 16, 20))
            height = float(np.clip(1 - p[9].y, 0.1, 1))
            if fingers == 2:
                sitar = True
            elif fingers == 4:
                sitar = False
        volume = height if fingers and linked else 0.0

        msg = f"Angle: {angle:.0f}  {'Sitar' if sitar else 'Bansuri'}" if linked else "Phone connect nahi"
        cv2.putText(frame, msg, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("LidWave Air Studio", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cam.release()
cv2.destroyAllWindows()