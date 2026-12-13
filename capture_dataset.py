import cv2
import mediapipe as mp
import os
import time
from datetime import datetime

# Drawing with RED dots/lines (Modern MediaPipe Tasks Vision)
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode
mp_drawing = mp.tasks.vision.drawing_utils
mp_connections = mp.tasks.vision.HandLandmarksConnections

# Drawing styles (Red dots and lines)
DOT = mp_drawing.DrawingSpec(color=(0,0,255), thickness=2, circle_radius=2)
LINE = mp_drawing.DrawingSpec(color=(0,0,255), thickness=2)

def safe_roi(frame, x1, y1, x2, y2):
    h, w = frame.shape[:2]
    x1 = max(0, x1); y1 = max(0, y1)
    x2 = min(w, x2); y2 = min(h, y2)
    if x2 <= x1 or y2 <= y1:
        return None
    return frame[y1:y2, x1:x2]

def main():
    sign = input("Enter ASL letter (A–Z): ").strip().upper()
    os.makedirs(f"dataset/{sign}", exist_ok=True)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam. Check permissions or try VideoCapture(1).")
        return

    saved = 0
    autosave = True         # auto-save every valid frame
    target = 200            # images per class

    # Configure HandLandmarker for Video stream
    options = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path="hand_landmarker.task"),
        running_mode=RunningMode.VIDEO,
        num_hands=1 ,
        min_hand_detection_confidence=0.7,
        min_tracking_confidence=0.7 ,
    )

    with HandLandmarker.create_from_options(options) as landmarker:
        while cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                print("Error: Failed to read frame from webcam.")
                break

            frame = cv2.flip(frame, 1)
            clean_frame = frame.copy()       # Keep a clean copy without drawings for saving

            # Convert to MediaPipe Image format
            rgb = cv2.cvtColor(clean_frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            # Video made requires a monotonically increasing timestamp in ms
            timestamp_ms = int(time.monotonic() * 1000)
            res = landmarker.detect_for_video(mp_image, timestamp_ms)

            crop = None
            if res.hand_landmarks:
                h, w = frame.shape[:2]
                hl = res.hand_landmarks [0]
                mp_drawing.draw_landmarks(
                    frame,
                    hl,
                    mp_connections.Hand_CONNECTIONS,
                    DOT,
                    LINE,
                )

                # Calculate bounding box
                xs = [int(pt.x * w) for pt in hl]
                ys = [int(pt.y * h) for pt in hl]
                x1, x2 = min(xs)-30, max(xs) + 30
                y1, y2 = min(ys)-30, max(ys) + 30
                crop = safe_roi(clean_frame, x1, y1, x2, y2)

                if crop is not None and autosave and saved < target:
                    fname = f"dataset/{sign}/{sign}_{datetime.now().strftime('%H%M%S')}.jpg"
                    cv2.imwrite(fname, crop)
                    saved += 1

                # Draw green bounding box on display frame
                cv2. rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 1)

            # UI Overlay
            cv2.putText(
                frame,
                f"Sign:{sign} Saved:{saved}/{target} [A]utosave:{'ON' if autosave else 'OFF'}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255,255,255),
                2,
            )
            cv2.putText(
                frame,
                "Press A toggle autosave | C manual capture | Q quit",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (200, 200, 200),
                1,
            )

            cv2.imshow("ASL Capture (RED dots/lines)", frame)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("a"):
                autosave = not autosave
            elif key == ord("c") and crop is not None:
                fname = f"dataset/{sign}/{sign}_{datetime.now().strftime('%H%M%S')}.jpg"
                cv2.imwrite(fname, crop)
                saved += 1
            elif key == ord("q") or (saved >= target):
                break

        cap.release()
        cv2.destroyAllWindows()
        print(f"Saved {saved} images for {sign}")


    if __name__ == "__main__":
        main()




