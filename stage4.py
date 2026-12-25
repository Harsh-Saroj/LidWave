import cv2
import numpy as np
import sounddevice as sd

RATE = 44100
SA = 196.0  # Sa ki pitch; kam karoge to sur aur neeche
NOTES = [SA * 2 ** (n / 12) for n in [0, 2, 4, 7, 9, 12, 14, 16]]
target = current = SA
volume = level = 0.0
phase = drone = clock = 0.0

def audio(out, frames, time, status):
    global current, level, phase, drone, clock
    f = current + (target - current) * np.linspace(0, 0.25, frames)  # meend
    current = f[-1]
    t = clock + np.arange(frames) / RATE
    clock += frames / RATE
    p = phase + np.cumsum(2 * np.pi * f * (1 + 0.006 * np.sin(2 * np.pi * 5 * t)) / RATE)
    phase = p[-1]
    d = drone + 2 * np.pi * (SA / 2) * np.arange(1, frames + 1) / RATE
    drone = d[-1]
    flute = np.sin(p) + 0.25 * np.sin(2 * p) + 0.1 * np.sin(3 * p)
    tanpura = np.sin(d) + 0.5 * np.sin(3 * d)
    v = np.linspace(level, volume, frames)
    level = volume
    out[:, 0] = v * (0.15 * flute + 0.04 * tanpura)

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
        cur = orb.detectAndCompute(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), None)

        if k is not None:
            results = [(*shift(ref, cur), a) for ref, a in ((ref90, 90), (ref110, 110))]
            count, dy, base = max(results)
            if count:
                angle = 0.7 * angle + 0.3 * (base + dy * k)
                i = int(np.clip((angle - 70) / 60 * len(NOTES), 0, len(NOTES) - 1))
                target, volume = NOTES[i], 1.0
                msg = f"Angle: {angle:.0f} deg"
            else:
                volume = 0.0
                msg = "Tracking lost"

        cv2.putText(frame, msg, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("LidWave", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("1"):
            ref90, k, volume = cur, None, 0.0
            msg = "Set 110 deg, press 2"
        if key == ord("2") and ref90 is not None:
            count, dy = shift(ref90, cur)
            if count and abs(dy) > 20:
                ref110, k = cur, 20 / dy
            else:
                msg = "Try again: press 2"
        if key == ord("q"):
            break

cam.release()
cv2.destroyAllWindows()
