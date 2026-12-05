"""Real-time hand + full-body tracking with dressed / not-dressed status.
Run:  python main.py --cam 0 --pose lite      (press q to quit)
"""
import argparse, time
import cv2
from src.capture import Camera
from src.tracker import Tracker, draw
from src.dress_checker import DressChecker, person_crop

COLORS = {"DRESSED": (0, 200, 0), "NOT DRESSED": (0, 0, 255), "UNKNOWN": (160, 160, 160)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cam", type=int, default=0)
    ap.add_argument("--pose", choices=["lite", "full", "heavy"], default="lite")
    ap.add_argument("--gpu", action="store_true")
    ap.add_argument("--no-nudenet", action="store_true", help="use skin-ratio fallback only")
    a = ap.parse_args()

    cam, tracker = Camera(a.cam), Tracker(a.pose, use_gpu=a.gpu)
    dress = DressChecker(use_nudenet=not a.no_nudenet)
    t0, last, fps = time.monotonic(), 0, 0.0
    last_ts = -1
    try:
        while True:
            frame = cam.read()
            if frame is None:
                time.sleep(0.005); continue
            ts = int((time.monotonic() - t0) * 1000)
            if ts <= last_ts: continue           # MediaPipe needs strictly increasing timestamps
            last_ts = ts
            tracker.submit(frame, ts)

            pose, hands, sides = tracker.snapshot()
            dress.submit(person_crop(frame, pose) if pose else None)
            draw(frame, pose, hands, sides)

            st = dress.state
            now = time.monotonic(); fps = 0.9 * fps + 0.1 / max(now - last, 1e-6) if last else 0; last = now
            cv2.rectangle(frame, (0, 0), (330, 64), (0, 0, 0), -1)
            cv2.putText(frame, f"{st.label} ({st.score:.2f})", (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, COLORS[st.label], 2)
            cv2.putText(frame, f"FPS {fps:.0f}  hands:{len(hands)}", (10, 54), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            cv2.imshow("Body Tracker", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"): break
    finally:
        dress.close(); tracker.close(); cam.release(); cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
