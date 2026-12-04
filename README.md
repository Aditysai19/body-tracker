# Body Tracker

Real-time **hand tracking**, **full-body pose tracking**, and a **dressed / not-dressed** status, all running locally.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py --cam 0 --pose lite
```
Options: `--pose full|heavy` (more accurate), `--gpu`, `--no-nudenet` (lightweight skin-ratio fallback).

## How it works
- **MediaPipe Tasks** PoseLandmarker (33 body points) + HandLandmarker (21 points x 2 hands) in async `LIVE_STREAM` mode.
- **Threaded capture**: always the newest frame, no buffer lag.
- **Dress checker** runs in its own thread (~2.5 Hz): NudeNet ONNX detector on the person crop, skin-ratio fallback, then EMA smoothing + hysteresis so the label doesn't flicker.
- No frames are saved or uploaded.

## Responsible use
Use only with the consent of the people on camera (moderation, dress-code, or safety use cases). The classifier is probabilistic and can be wrong; do not use it as sole evidence for decisions about people.
