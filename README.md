# LidWave 

A real-time **spatial gesture & tilt-controlled musical instrument** that turns your **laptop lid** into a pitch controller and your **webcam** into a hand-tracking volume & instrument deck.

- **Live Web Studio:** https://lidwave.surge.sh
- **Standalone Windows App (`LidWave.exe`):** Download from [GitHub Releases](https://github.com/Harsh-Saroj/LidWave/releases) (no Python or terminal commands required).

---

## Origin, Logic & AI Credits

The idea of using the laptop lid for pitch, read from the phone's accelerometer, and the webcam for volume and finger gestures, is mine. So is the build order, from `stage1.py` through `app.py`.

The Python synthesis, the OpenCV and MediaPipe detection, and the Phyphox scripts were written by me with coding help from **Claude**.

The 3D interface, the in-browser Web Audio and MediaPipe JS, the WebRTC QR phone pairing, the Surge deployment and the PyInstaller `LidWave.exe` build were made with help from **Antigravity**.

---

## Features

- **Pitch from the lid.** The phone on the lid sends its tilt, and the angle between 70 and 130 degrees is cut into 8 notes: a G major pentatonic from 196 Hz to 493.9 Hz. On the website the phone pairs with a QR code instead of Phyphox.
- **Volume from your hand.** The webcam tracks your palm height, and a fist mutes the note.
- **Six instruments by finger pattern.** Hold a pattern for a few frames and the instrument switches. The list is in the next section.
- **A 3D stage in the browser.** It reacts while you play, with a live waveform and a camera window in the corner.
- **Two ways to play.** The desktop app does the sound in Python and reads the phone over Wi-Fi with Phyphox. The browser version needs no install, but it needs internet, because MediaPipe and Three.js load from a CDN.

---

##  Instrument Gestures

| # | Instrument | Gesture (`Index, Middle, Ring, Little`) | Sound Profile |
|---|---|---|---|
| 1 | **Bansuri** | Index finger (`1, 0, 0, 0`) | Sustain · 3 harmonics |
| 2 | **Sitar** | Index + Middle (`1, 1, 0, 0`) | Pluck `0.6s` · 7 harmonics |
| 3 | **Harmonium** | Index + Middle + Ring (`1, 1, 1, 0`) | Sustain · 6 harmonics |
| 4 | **Piano** | Four fingers (`1, 1, 1, 1`) | Decay `0.8s` · 5 harmonics |
| 5 | **Guitar** | Index + Little (`1, 0, 0, 1`) | Pluck `0.5s` · 5 harmonics |
| 6 | **Santoor** | Little finger only (`0, 0, 0, 1`) | Spark `0.2s` · 5 harmonics |

- **Fist (`0, 0, 0, 0`):** Silence

---

## How to Run

### From source

```powershell
git clone https://github.com/Harsh-Saroj/LidWave.git
cd LidWave
pip install -r requirements.txt
python app.py
```

Your browser opens at http://localhost:8000. Paste the phone's Phyphox address into the popup, or pass it on the command line:

```powershell
python app.py http://192.168.1.5:8080
```

Press q in the camera window to stop.

### The Windows app

Download LidWave.exe from Releases and double click it. It is the same app packed with PyInstaller, so it unpacks itself first and takes a few seconds to start. No Python needed.

### In the browser

Open https://lidwave.surge.sh. Nothing to install, but it needs internet, because MediaPipe, Three.js and PeerJS load from a CDN.

### The phone

1. Install Phyphox on the phone.
2. Open the Accelerometer experiment and turn on Remote access. It shows an address like http://192.168.1.5:8080.
3. Put the phone on the lid.
4. Paste that address into the app's popup. The phone and the laptop have to be on the same Wi-Fi.

On the hosted page the phone pairs with a QR code instead, and Phyphox is not needed. That page cannot talk to Phyphox directly, because it is https and Phyphox is plain http on your network, so the browser blocks it.

---

##  Project Structure & Build Progression

- `stage1.py` → `stage4.py` — Early lid-angle tracking & audio synthesis prototypes
- `phone.py` — Standalone Phyphox accelerometer angle reader
- `hand1.py` — Standalone MediaPipe hand landmark & finger-count test
- `air.py` — Combined camera-based tilt + hand-tracking prototype
- `final.py` — Phyphox + MediaPipe + dual-instrument synthesis
- `app.py` — Full multi-instrument backend server, live camera feed, and audio engine (also PyInstaller-compatible via `sys._MEIPASS`)
- `index.html` — Redesigned 3D cosmic web UI + browser Web Audio, MediaPipe JS, and WebRTC QR pairing
- `hand_landmarker.task` — MediaPipe HandLandmarker model file
- `requirements.txt` — Python dependencies

---

## License

MIT © Harsh Saroj
