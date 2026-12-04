# SafeSight — On-Device Body & Hand Tracking with Dress-Compliance Safety Monitoring

Final-year project. Real-time full-body + hand tracking that estimates whether a person is **dressed / partially covered / not dressed**, raises a **safety warning**, and auto-protects privacy — entirely on the user's device.

**Live demo:** https://aditysai19.github.io/body-tracker/ (open `index.html` via GitHub Pages, allow camera)
**Python edition:** `main.py` (NudeNet-based detector, see below)

## Problem statement
Existing moderation / body-tracking tools are usually cloud APIs or black-box SDKs: video leaves the device, results are binary with no explanation, they fail on poor lighting or partial bodies, are biased by fixed skin-colour ranges, and keep no audit trail.

## What SafeSight does differently
| Drawback in typical tools | SafeSight solution |
|---|---|
| Frames uploaded to a cloud server (privacy risk, latency, cost) | 100% on-device (MediaPipe WASM/WebGL); no upload, no recording |
| Black-box yes/no | Explainable: per-region skin coverage (torso / arms / legs), exposure score, reason text |
| Fixed skin-colour thresholds → bias across skin tones & lighting | **Adaptive skin calibration** from the user's own face (Cr/Cb reference), recalibration button |
| False alarms on dark, over-exposed or partial views | **Input-quality gating**: lighting, distance, body visibility; no decision when quality is low |
| Flickering labels | EMA temporal smoothing + hysteresis + configurable hold time |
| Only "flag" the content | **Auto-pixelate** the person, banner + sound warning, acknowledgement |
| Mouse/keyboard only | **Hands-free control**: hold open palm 1.2 s to acknowledge; live gesture recognition |
| No evidence trail | **Audit log** (events only, no images) with CSV/JSON export |
| One-size-fits-all strictness | Threshold, hold time, pixelate, sound, overlay settings |
| Pose only | Posture (standing / sitting / lying, arms raised) from landmark geometry |

## Architecture
```
Camera → MediaPipe PoseLandmarker (33 pts) + HandLandmarker (2x21 pts)
       → Quality gate (light, distance, visibility)
       → Adaptive skin reference (face Cr/Cb)
       → Region sampling along limb segments / torso quad
       → EMA smoothing → weighted exposure score → hysteresis state machine
       → Alert manager (hold time, banner, sound, pixelate, ack) → Audit log
```
Exposure score = 0.5·torso + 0.2·arms + 0.3·legs (weights renormalised over visible regions).
States: DRESSED · PARTIALLY COVERED (e.g. sleeveless / shorts) · NOT DRESSED · UNKNOWN (low quality).

## Limitations (state these in your report)
- Colour-based exposure estimation is a heuristic: skin-coloured clothing, tattoos, strong coloured light or very dark skin in poor light can cause errors.
- Not a nudity classifier by itself; the Python edition adds a trained detector (NudeNet) for stronger accuracy.
- Single person; frontal views work best.

## Evaluation plan (recommended for viva)
Collect consented test clips (varied skin tones, lighting, clothing types); label per-clip ground truth; report accuracy, precision, recall, F1, confusion matrix, false-alarm rate per hour, and FPS on 2–3 devices. Compare against the fixed-threshold baseline to show the benefit of adaptive calibration + quality gating.

## Future scope
Multi-person tracking, TF.js/ONNX clothing-segmentation model, edge deployment (Raspberry Pi / Jetson), PWA offline mode, access-controlled dashboards.

## Run locally (Python edition)
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py --cam 0 --pose lite
```

## Responsible use
Use only with the consent of the people on camera, for moderation, dress-code or safety purposes. Outputs are probabilistic and must not be the sole basis for decisions about a person.
