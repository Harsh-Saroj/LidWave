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

## Instrument Gestures

Fingers are listed in the order index, middle, ring, little, and 1 means that finger is up. Hold a pattern for a few frames and the instrument switches.

| Instrument | Fingers | Sound |
|---|---|---|
| Bansuri | 1 0 0 0 | sustained, 3 harmonics |
| Sitar | 1 1 0 0 | plucked, repeats every 0.6s, 7 harmonics |
| Harmonium | 1 1 1 0 | sustained, 6 harmonics |
| Piano | 1 1 1 1 | decaying, repeats every 0.8s, 5 harmonics |
| Guitar | 1 0 0 1 | plucked, repeats every 0.5s, 5 harmonics |
| Santoor | 0 0 0 1 | short, repeats every 0.2s, 5 harmonics |

A fist (0 0 0 0) mutes the instrument.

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

## Project Structure

- stage1.py to stage4.py: camera-based lid tracking and the first audio attempts. stage4 measures the lid from camera features instead of frame shifting, which I replaced with the phone accelerometer afterwards.
- phone.py: prints the lid angle from Phyphox in the terminal.
- hand1.py: hand landmarks and finger count, nothing else.
- air.py: camera lid tracking and hand control together.
- final.py: Phyphox plus hand control, two instruments.
- app.py: the real one. HTTP server, Phyphox reader, hand tracking, six instruments.
- index.html: the web studio. Web Audio, MediaPipe in JS, QR pairing, Three.js stage.
- hand_landmarker.task: the MediaPipe model.
- requirements.txt: Python packages, no versions pinned

---

## License

MIT © Harsh Saroj
