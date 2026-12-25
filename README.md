# LidWave 🎵

A real-time **spatial gesture & tilt-controlled musical instrument** that turns your **laptop lid** into a pitch controller and your **webcam** into a hand-tracking volume & instrument deck.

- **Live Web Studio:** https://lidwave.surge.sh
- **Standalone Windows App (`LidWave.exe`):** Download from [GitHub Releases](https://github.com/Harsh-Saroj/LidWave/releases) (no Python or terminal commands required).

---

## 💡 Origin, Logic & AI Credits

I want to be completely transparent about how **LidWave** was built:

- **Core Idea, Logic & Build Architecture — Harsh Saroj**
  The concept of fusing laptop lid inclination (via phone accelerometer) with webcam hand height for volume and finger-count gestures to switch instruments—along with the step-by-step engineering progression from `stage1.py` through `app.py`—was **my own thinking and design**.
- **Code Implementation — Harsh Saroj + Claude**
  The Python synthesis, OpenCV/MediaPipe detection, and Phyphox sensor scripts were written by me with coding assistance from **Claude**.
- **UI/UX Redesign, 3D Web Studio & Packaging — Antigravity**
  The cosmic obsidian-and-gold 3D interface (inspired by *JUNKBRANDING* from Awwwards 3D), in-browser Web Audio / MediaPipe JS / WebRTC QR phone pairing, Surge deployment, and standalone PyInstaller `LidWave.exe` build were created with help from **Antigravity**.

---

## ✨ Features

- **Pitch Control (`70°–130°` → G3 Pentatonic Scale):** Smoothly maps laptop lid tilt (via Phyphox `accY` / `accZ` locally, or built-in WebRTC QR phone pairing on the website) to **`Sa, Re, Ga, Pa, Dha, Sa′, Re′, Ga′`** (`196.0 Hz` – `493.9 Hz`).
- **Hand Height → Volume:** MediaPipe tracks your palm height to control dynamics smoothly; making a **fist** silences the instrument cleanly.
- **6 Instruments via Finger Gestures:** Debounced switching across harmonic additive waveforms.
- **3D Cosmic Stage:** Real-time Three.js golden orbital stage with 6 morphing instrument sculptures, live waveform oscilloscope, edge-anchored telemetry HUD, and framed camera portal.
- **Two Ways to Play:**
  1. **Local Desktop (`app.py` or `LidWave.exe`):** Exact Python `sounddevice` + OpenCV + MediaPipe + local Wi-Fi Phyphox support.
  2. **Browser Web Studio (`https://lidwave.surge.sh`):** Zero setup—uses bundled `hand_landmarker.task`, Web Audio API synth, **QR Phone Lid Pairing (WebRTC)** on PC, and **Mobile Solo Mode** on phones.

---

## 🖐️ Instrument Gestures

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

## 🚀 How to Run (Windows PowerShell)

### Option 1 — Run from Source (`app.py`)
```powershell
git clone https://github.com/Harsh-Saroj/LidWave.git
cd LidWave
pip install -r requirements.txt
python app.py
```
Your browser opens **`http://localhost:8000`**. Enter your phone's **Phyphox URL** (e.g., `http://192.168.1.5:8080`) right inside the popup modal—or pass it as an argument:
```powershell
python app.py http://192.168.1.5:8080
```
Press **`q`** in the Camera window to stop.

### Option 2 — One-Click Windows App (`LidWave.exe`)
Download `LidWave.exe` from [GitHub Releases](https://github.com/Harsh-Saroj/LidWave/releases) and double-click it (takes ~15s to unpack on launch). No Python or `pip` required.

### Option 3 — Play Directly in Browser
Open **https://lidwave.surge.sh** (zero downloads, zero commands).

---

## 🗂️ Project Structure & Build Progression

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
