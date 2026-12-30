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
import subprocess
import numpy as np
import mediapipe as mp
import time
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

BASE_DIR = "/Users/klong/Documents/Github/Student-Developer-Showcase"
MODEL_PATH = os.path.join(BASE_DIR, "hand_landmarker.task")
CLF_PATH = os.path.join(BASE_DIR, "asl_model.joblib")

# Load trained classifier
clf = joblib.load(CLF_PATH)
print("Classifier loaded:", clf.classes_)

# Alert colors (BGR): Red = critical, Yellow = general need
COLORS = {
    "PAIN": (0, 0, 255),
    "HEART": (0, 0, 255),
    "BLOOD": (0, 0, 255),
    "ALLERGY": (0, 0, 255),
    "WATER": (0, 255, 255),
}

def speak(text):
    subprocess.Popen(["say", text])


def build_features(hands):
    vec = np.zeros(126, dtype=np.float32)
    for h_idx, lm in enumerate(hands[:2]):
        base = h_idx * 63
        for j, p in enumerate(lm):
            idx = base + j * 3
            vec[idx] = p.x
            vec[idx + 1] = p.y
            vec[idx + 2] = p.z
    return vec


class ASLState:
    def __init__(self):
        self.latest_result = None
        self.latest_label = "Show your hands..."
        self.stable_label = None
        self.stable_count = 0
        self.locked_label = None
        self.locked_conf = 0.0
        self.last_spoken_label = None
        self.last_spoken_time = 0.0
        self.last_hand_time = 0.0
        self.last_locked_time = 0.0
        self.lock_cooldown = 1.5

    def callback(self, result, output_image, timestamp):
        self.latest_result = result
        n_hands = len(result.hand_landmarks) if result.hand_landmarks else 0
        now = time.time()

        if n_hands > 0:
            self.latest_result = result
            n_hands = len(result.hand_landmarks) if result.hand_landmarks else 0
            now = time.time()

            if n_hands > 0:
                self.last_hand_time = now

                # Cooldown and keep last locked word for 1.5s
                if now - self.last_locked_time < self.lock_cooldown:
                    return

            feat = build_features(result.hand_landmarks)
            features = feat.reshape(1, -1)

            label = str(clf.predict(features)[0]).upper()
            proba = clf.predict_proba(features)[0]
            conf = float(max(proba))

            self.locked_label = label
            self.locked_conf = conf
            self.latest_label = f"{label} ({conf * 100:.0f}%)"

            if label == self.stable_label:
                self.stable_count += 1
            else:
                self.stable_label = label
                self.stable_count = 1

            # Always show percentage
            if self.stable_count >= 4 and conf >= 0.70:
                if (
                    (self.last_spoken_label is None)
                    or (label != self.last_spoken_label)
                    or (now - self.last_spoken_time > 3.0)
                ):
                    speak(label)
                    self.last_spoken_label = label
                    self.last_spoken_time = now
                    self.last_locked_time = now

        else:
            self.stable_label = None
            self.stable_count = 0
            self.latest_label = "Show your hands..."

            # Keep locked_label for 1 second after hand disappears
            if now - self.last_hand_time > 1.0:
                self.locked_label = None
                self.locked_conf = 0.0

state = ASLState()

# Set MediaPipe HandLandmarker (LIVE_STREAM async mode)
base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.LIVE_STREAM,
    num_hands=2,
    min_hand_detection_confidence=0.3,
    min_hand_presence_confidence=0.3,
    min_tracking_confidence=0.3,
    result_callback=state.callback,
)
detector = vision.HandLandmarker.create_from_options(options)

# Camera
cam = cv2.VideoCapture(0)
cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cam.isOpened():
    print("ERROR: Could not open camera.")
    raise SystemExit(1)

print("Press 'Q' to quit.")
frame_counter = 0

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

    detector.detect_async(mp_image, timestamp_ms)
    display = frame.copy()

    # Draw latest hand landmarks if available
    if state.latest_result and getattr(state.latest_result, "hand_landmarks", None):
        h, w, _ = display.shape
        for hand in state.latest_result.hand_landmarks:
            for p in hand:
                cx, cy = int(p.x * w), int(p.y * h)
                cv2.circle(display, (cx, cy), 4, (0, 255, 0), -1)

    # Draw alert banner
    word = None
    Cond = 0.0

    if state.locked_label is not None and state.locked_conf > 0:
        word = str(state.locked_label).strip().upper()
        conf = float(state.locked_conf)
    elif state.latest_label and "(" in state.latest_label:
        word = state.lastest_label.split(" ")[0].strip().upper()
        try:
            conf = float(state.latest_label.split(" ")[1].split("(")[1].split("%")[0]) / 100.0
        except Exception:
            conf = 0.0

    if word in COLORS:
        color = COLORS[word]
        cv2.rectangle(display, (0, 0), (640, 90), color, -1)
        cv2.putText(
            display,
            f"{word} ({conf * 100:.0f}%)",
            (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (255, 255, 255),
            3,
        )

    else:
        cv2.putText(
            display,
            "Show your hands...",
            (20, 60),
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


