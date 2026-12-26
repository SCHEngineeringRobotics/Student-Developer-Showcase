"""
Offline Medical ASL Emergency Translator.
Extract 21 hand landmarks from dataset images using MediaPipe Tasks API (v1.3.0 compatible).
Author: Kaylin Long
"""

import os
import csv
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

DATASET_DIR = "dataset"
MODEL_PATH = "hand_landmarker.task"
OUTPUT_CSV = "landamarks.csv"
SIGNS = ["PAIN", "ALLERGY", "WATER", "HEART", "BLOOD"]

# Create MediaPipe HandLandmarker (IMAGE mode for static photos)
base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.IMAGE,
    num_hands=1,       # Assume one hand per frame
)
detector = vision.HandLandmarker.create_from_options(options)

rows_written = 0
skipped = 0

with open(OUTPUT_CSV, "w", newline="") as f:
    writer = csv.writer(f)
    header = ["label"]
    for i in range(21):
        header += [f"x{i}", f"y{i}", f"x{i}"]
    writer.writerow(header)

    for sign in SIGNS:
        sign_dir = os.path.join(DATASET_DIR, sign)
        if not os.path.isdir(sign_dir):
            print(f"[WARN] Missing folder: {sign_dir}")
            continue

        for fname in sorted(os.listdir(sign_dir)):
            if not fname.lower().endswith((".jpg", ".png")):
                continue

            path = os.path.join(sign_dir, fname)
            img = cv2.imread(path)
            if img is None:
                skipped += 1
                continue

            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            result = detector.detect(mp_image)

            if not result.hand_landmarks:
                skipped += 1      # Hands down (not captured)
                continue

            Im = result.hand_landmarks[0]       # First hand, 21 points
            row = [sign]
            for p in Im:
                row += [p.x, p.y, p.z]
            writer.writerow(row)
            rows_written += 1

        print(f"[DONE] {sign} processed.")

    detector.close()
    print(f"\nFinished. Rows written: {rows_written}, skipped (no hand): {skipped}")
    print(f"Saved CSV to: {OUTPUT_CSV}")


