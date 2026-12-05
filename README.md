# SafeSight — On-Device Vision Safety Console

Real-time **full-body + hand tracking** with **learned person / skin / clothes segmentation** to classify a person as **DRESSED · PARTIALLY COVERED · NOT DRESSED**, raise a **safety warning**, and protect privacy — all inside the browser. No upload, no recording.

**Live demo:** https://aditysai19.github.io/body-tracker/  ·  **Python edition:** `main.py` (NudeNet detector)

## Problem statement
Typical moderation / tracking tools are cloud APIs or colour-threshold demos: video leaves the device, results are unexplained yes/no, objects and walls get mistaken for skin, skin-tone bias is common, poor input causes false alarms, and there is no audit trail.

## Key contributions
| Common drawback | SafeSight solution |
|---|---|
| Objects / walls / furniture detected as body parts | **Multiclass segmentation** (background, hair, body-skin, face, clothes, accessories) — only pixels belonging to a person are ever measured; background can never count as skin |
| False pose / hand detections on objects | **On-person validation**: torso landmarks and hand keypoints must fall on segmented person pixels, otherwise they are rejected and counted in "Rejected objects" |
| Skin-tone bias from fixed colour thresholds | Model decides skin vs clothes (tone-independent); a **face-calibrated Cr/Cb check** then verifies model skin pixels (dual-evidence fusion) |
| Unexplained yes/no | Exposure gauge, per-region skin coverage, body-map heatmap, reason text, exposure timeline |
| False alarms in poor conditions | Quality gate: lighting, distance, torso visibility → "no decision" instead of a guess |
| Flickering labels | EMA smoothing, hysteresis, configurable hold time |
| Only flags content | Banner + sound + **Privacy Shield** (auto-pixelate the person) + acknowledgement |
| Mouse-only control | Hands-free: hold open palm 1.2 s to acknowledge; live gesture recognition; keyboard shortcuts |
| Cloud privacy risk | 100 % on-device (WASM/WebGL); consent gate before camera start |
| No evidence trail | Event-only audit log (no images) with CSV/JSON export |

## Architecture
```
Camera ─► PoseLandmarker (33 pts) ─┐
       ├► HandLandmarker (2×21)  ──┤
       └► ImageSegmenter (6 classes)┤
                                   ▼
  Validation (on-person, quality gate) ─► Region sampling (torso / arms / legs)
  ─► Face-calibrated colour verification ─► EMA + weighted exposure score
  ─► Hysteresis state machine ─► Alert manager (hold, banner, sound, shield, ack) ─► Audit log
```
Exposure score = 0.5·torso + 0.2·arms + 0.3·legs, renormalised over measurable regions.

## Limitations (state these in your report)
- The segmentation model is low-resolution (256×256) and can mislabel tight skin-coloured clothing, tattoos, gloves or heavy shadows.
- It estimates visible skin exposure; it is not a certified nudity classifier. The Python edition adds a trained detector for stronger evidence.
- Single person, front-facing views work best.

## Evaluation plan
Collect consented clips (varied skin tones, lighting, clothing, backgrounds with skin-coloured objects). Report accuracy, precision, recall, F1, confusion matrix, false-alarm rate per hour and FPS on 2–3 devices. Compare **baseline (fixed colour threshold)** vs **SafeSight (segmentation + validation + calibration)** to quantify the reduction in object false positives.

## Future scope
Multi-person tracking, higher-resolution clothing segmentation, server-side NudeNet verification of cropped frames, PWA/offline mode, edge deployment.

## Run the Python edition
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py --cam 0 --pose lite
```

## Responsible use
Use only with the consent of everyone in view, for moderation, dress-code or safety purposes. Outputs are probabilistic and must not be the sole basis for decisions about a person.
