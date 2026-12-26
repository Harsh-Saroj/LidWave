import json, math, socket, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlparse, parse_qs
import cv2
import numpy as np
import sounddevice as sd
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

HERE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
URL = sys.argv[1].strip().rstrip("/") if len(sys.argv) > 1 else ""
if URL and not URL.startswith(("http://", "https://")):
    URL = "http://" + URL

RATE = 44100
# naam: (harmonics, decay, repeat seconds)  decay 0 = lagatar sur
INST = [
    ("Bansuri",   [1, .25, .08], 0, 0),
    ("Sitar",     [1, .7, .6, .5, .4, .3, .25], 4, .6),
    ("Harmonium", [1, .8, .6, .4, .35, .25], 0, 0),
    ("Piano",     [1, .5, .25, .12, .06], 3, .8),
    ("Guitar",    [1, .6, .35, .2, .1], 5, .5),
    ("Santoor",   [1, .2, .6, .1, .3], 8, .2),
]
# (tarjani, madhyama, anamika, chhoti) khuli = 1
GESTURES = {(1, 0, 0, 0): 0, (1, 1, 0, 0): 1, (1, 1, 1, 0): 2,
            (1, 1, 1, 1): 3, (1, 0, 0, 1): 4, (0, 0, 0, 1): 5}
STEPS = [0, 2, 4, 7, 9, 12, 14, 16]
S = {"angle": 90.0, "note": 0, "inst": 0, "mute": False, "linked": False,
     "hand": False, "master": 70, "level": 0, "url": URL, "gesture": ""}
volume = level = phase = age = preview = 0.0
played = None
jpg = b""


def read_phone():
    while True:
        target = S.get("url", "").strip().rstrip("/")
        if not target:
            S["linked"] = False
            time.sleep(0.25)
            continue
        try:
            data = json.load(urlopen(target + "/get?accY&accZ", timeout=3))["buffer"]
            y, z = data["accY"]["buffer"][-1], data["accZ"]["buffer"][-1]
            if y is not None and z is not None:
                S["angle"] = 0.7 * S["angle"] + 0.3 * (90 + math.degrees(math.atan2(z, y)))
                S["note"] = int(np.clip((S["angle"] - 70) / 60 * 8, 0, 7))
                S["linked"] = True
        except Exception:
            S["linked"] = False
        time.sleep(0.05)


class Web(BaseHTTPRequestHandler):
    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/frame"):
            # camera sirf isi laptop par dikhega
            local = self.client_address[0] == "127.0.0.1"
            self.reply(jpg if local else b"", "image/jpeg")
        elif self.path == "/state":
            self.reply(json.dumps(S).encode(), "application/json")
        else:
            self.reply((HERE / "index.html").read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        global preview, age
        q = parse_qs(urlparse(self.path).query)
        k, v = q.get("k", [""])[0], q.get("v", [""])[0]
        if k == "url":
            raw = v.strip().rstrip("/")
            if raw and not raw.startswith(("http://", "https://")):
                raw = "http://" + raw
            if not raw or raw.startswith(("http://", "https://")):
                S["url"] = raw
                S["linked"] = False
        elif v.isdigit():
            if k == "inst" and int(v) < len(INST):
                S["inst"], preview, age = int(v), time.time() + 1.5, 0.0
            elif k == "master":
                S["master"] = min(int(v), 100)
            elif k == "mute":
                S["mute"] = not S["mute"]
        self.reply(b"ok", "text/plain")

    def log_message(self, *args):
        pass


def audio(out, frames, t_info, status):
    global level, phase, age, played
    key = (S["note"], S["inst"])
    if key != played:
        played, age = key, 0.0
    name, harmonics, decay, repeat = INST[S["inst"]]
    freq = 196.0 * 2 ** (STEPS[S["note"]] / 12)
    p = phase + 2 * np.pi * freq * np.arange(1, frames + 1) / RATE
    phase = p[-1] % (2 * np.pi)
    t = age + np.arange(frames) / RATE
    age += frames / RATE
    wave = sum(a * np.sin(n * p) for n, a in enumerate(harmonics, 1)) / sum(harmonics)
    if decay:
        wave = wave * np.exp(-decay * (t % repeat)) * np.minimum((t % repeat) / .005, 1)
    target = volume
    if time.time() < preview:
        target = .8
    if S["mute"]:
        target = 0.0
    target *= S["master"] / 100
    v = np.linspace(level, target, frames)
    level = target
    out[:, 0] = 0.3 * v * wave


detector = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=str(HERE / "hand_landmarker.task")), num_hands=1))
server = ThreadingHTTPServer(("0.0.0.0", 8000), Web)
threading.Thread(target=server.serve_forever, daemon=True).start()
threading.Thread(target=read_phone, daemon=True).start()

try:
    ip = socket.gethostbyname(socket.gethostname())
except OSError:
    ip = "localhost"
print("Laptop par kholein:  http://localhost:8000")
print(f"Phone/dusre device par:  http://{ip}:8000")

cam = cv2.VideoCapture(0)
if not cam.isOpened():
    print("Camera nahi khul paya! Webcam check karein ya browser mein http://localhost:8000 kholein.")
webbrowser.open("http://localhost:8000")
seen, count, applied = None, 0, None
try:
    with sd.OutputStream(samplerate=RATE, channels=1, callback=audio):
        while True:
            ok, frame = cam.read()
            if not ok:
                time.sleep(0.05)
                continue
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            hands = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).hand_landmarks
            shape, height = None, 0.0
            if hands:
                p = hands[0]
                h, w = frame.shape[:2]

                def dist(i):
                    return ((p[i].x - p[0].x) * w) ** 2 + ((p[i].y - p[0].y) * h) ** 2

                shape = tuple(int(dist(i) > dist(i - 2)) for i in (8, 12, 16, 20))
                height = float(np.clip(1 - p[9].y, 0.1, 1))
                for q in p:
                    cv2.circle(frame, (int(q.x * w), int(q.y * h)), 4, (255, 255, 255), -1)
            # gesture 6 frame tak same rahe tabhi instrument badlo
            count = count + 1 if shape == seen else 0
            seen = shape
            if count >= 6 and shape != applied:
                applied = shape
                if shape in GESTURES:
                    S["inst"] = GESTURES[shape]
            S["hand"] = shape is not None
            S["gesture"] = ",".join(map(str, shape)) if shape else ""
            volume = height if shape and any(shape) else 0.0
            S["level"] = round(volume * 100)

            jpg = cv2.imencode(".jpg", frame)[1].tobytes()
            cv2.imshow("Camera (q = band)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
except KeyboardInterrupt:
    pass
finally:
    cam.release()
    cv2.destroyAllWindows()
