import cv2
import numpy as np
import sounddevice as sd

RATE = 44100
freq = 440.0
volume = 0.0
phase = 0.0

def audio(out, frames, time, status):
    global phase
    steps = phase + 2 * np.pi * freq * np.arange(1, frames + 1) / RATE
    out[:, 0] = volume * np.sin(steps)
    phase = steps[-1] % (2 * np.pi)

cam = cv2.VideoCapture(0)
prev = None
total = 0.0
base = None
scale = None

with sd.OutputStream(samplerate=RATE, channels=1, callback=audio):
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
            angle = 90 + (total - base) * scale
            angle_clip = min(max(angle, 70), 130)
            freq = 220 * 2 ** ((angle_clip - 70) / 30)
            volume = 0.2
            text = f"Angle: {angle:.0f} deg"

        cv2.putText(frame, text, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("LidWave", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("1"):
            base = total
            scale = None
            volume = 0.0
        if key == ord("2") and base is not None and abs(total - base) > 20:
            scale = 20 / (total - base)
        if key == ord("q"):
            break

cam.release()
cv2.destroyAllWindows()