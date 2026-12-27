"""
Offline Medical ASL Emergency Translator
Real-time recognition using trained RandomForest model + MediaPipe Tasks API.
Author Kaylin

Attribution & Originality Notice:
Inspired by and initially based on Isnarjr/ASL-Sign-Recognition
(https://github.com/Isnarjr/ASL-Sign-Recognition).
The legacy MediaPipe mp.solutions + Keras code was deprecated and incompatible with the current Python 3.14 / MediaPipe 1.3.0. environment.
Therefore, this script has been completely rewritten from scratch to serve as a real-time recognition of 5 critical emergency medical signs (PAIN, ALLERGY, WATER, BLOOD).
This real-time OpenCV + MediaPipe Tasks API + RandomForest pipeline is for offline hospital triage.
"""

import os
import cv2
import joblib
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

BASE_DIR = "/Users/klong/Documents/Github/Student-Developer-Showcase"
MODEL_PATH = os.path.join(BASE_DIR, "hand_landmarker.task")
CLF_PATH = os.path.join(BASE_DIR, "asl_model.joblib")

# Load trained classifier
clf = joblib.load(CLF_PATH)
print("Classifier loaded:", clf.classes_)

base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
)
detector = vision.HandLandmarker.create_from_options(options)

# Camera
cam = cv2.VideoCapture(0)
cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cam.isOpened():
    print("ERROR: Could not open camera.")
    raise SystemExit(1)

# Alert colors (BGR): Red = critical, Yellow = general need
COLORS = {
    "PAIN": (0, 0, 255),
    "HEART": (0, 0, 255),
    "BLOOD": (0, 0, 255),
    "AllERGY": (0, 255, 255),
    "Water": (0, 255, 255),
}

last_label = None
frame_counter = 0
last_conf = 0.0

print("Press 'Q' to quit.")

while True:
    ret, frame = cam.read()
    if not ret or frame is None:
        print("Failed to read frame.")
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    timestamp_ms = int(frame_counter * (1000 / 30))
    frame_counter += 1

    result = detector.detect_for_video(mp_image, timestamp_ms)
    display = frame.copy()

    if result.hand_landmarks:
        lm = result.hand_landmarks[0]

        # Run classifier every 3 frames to keep UI smooth
        if frame_counter % 2 == 0:
            features = []
            for p in lm:
                features += [p.x, p.y, p.z]
            features = np.array([features], dtype=np.float32)

            label = clf.predict(features)[0]
            proba = clf.predict_proba(features)[0]
            conf = float(max(proba))
            last_label = label
            last_conf = conf

        label = last_label if last_label is not None else "UNKNOWN"
        conf = last_conf

        h, w, _ = display.shape
        for p in lm:
            cx, cy = int(p.x * w), int(p.y * h)
            cv2.circle(display, (cx, cy), 4, (0, 255, 0), -1)

        color = COLORS.get(label, (255, 255, 255))
        cv2.rectangle(display, (0, 0), (w, 120), color, -1)
        cv2.putText(
            display,
            f"{label} ({conf*100:.0f}%)",
            (20, 65),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2,
            (255, 255, 255),
            3,
        )
    else:
        cv2.putText(
            display,
            "Show your hand...",
            (30, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (200, 200, 200),
            2,
        )

        cv2.imshow("Medical ASL Live Translator", display)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == ord("Q"):
            break

cam.release()
detector.close()
cv2.destroyAllWindows()
print("Done.")


