"""
Project: Offline Medical ASL Emergency Translator (2026-KLong-FinalProject)
Author: Kaylin Long

Attribution & Originality Notice:
This project was inspired by and initially based on the open-source repository "ASL-Sign-Recognition" by GitHub user Isnajr
(https://github.com/Isnajr/ASL-Sign-Recognition).

However, the original codebase was deprecated and incompatible with the current Python/MediaPipe environment.
Therefore, this script has been completely rewritten from scratch by the author to serve a new purpose:
capturing and recognizing 5 critical emergency medical signs (PAIN, ALLERGY, WATER, HEART, BLOOD) for offline hospital triage.
All current logic, including the OpenCV camera pipline, dataset capture loop, and UI overlay, is original work created for this medical project.

"""


import cv2
import os
import time
from datetime import datetime

import now

CAPTURE_INTERVAL = 0.5          # Seconds between auto-saved images (0.5 = 2 fps)
TARGET = 750

# Select one of the 5 medical words
medical_words = ["PAIN", "ALLERGY", "WATER", "HEART", "BLODD"]
print("Available medical words:")
for i, word in enumerate(medical_words, 1):
    print(f"{i}. {word}")

choice = input("Enter medical word: ").strip().upper()
sign = medical_words[int(choice)-1] if (choice.isdigit() and 1 <= int(choice) <= 5) else (choice if choice in medical_words else "PAIN")

os.makedirs(f"dataset/{sign}", exist_ok=True)


# Open the default camera (Core logic from working test_cam.py)
cam = cv2.VideoCapture(0)

# Get default frame width and height
frame_width = int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Define the codec and create VideoWriter object (from test_cam.py)
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(f'output_{sign}.mp4', fourcc, 20.0, (frame_width, frame_height))

saved_count = 0
target = 750
autosave = True
frame_counter = 0
last_capture_time = 0.0
failed_reads = 0
MAX_FAILED_BEADS = 30

print(f"Camera opened for: {sign}")
print("Press 'A' to toggle autosave, 'C' manual capture, 'Q' quit.")
print(f"Auto-save interval: {CAPTURE_INTERVAL}s | Target: {TARGET} images")


# Main camera loop
while True:
    ret, frame = cam.read()

    if not ret or frame is None:
        failed_reads += 1
        print("Error: Failed to read frame.")
        if failed_reads >= MAX_FAILED_BEADS:
            print("Camera buffer locked. Exiting safely.")
        break
        time.sleep(0.05)
        continue

    failed_reads = 0

    # Flip horizontally so it looks like a mirror
    frame = cv2.flip(frame, 1)
    display_frame = frame.copy()

    # Write to video (same as test_cam.py)
    out.write(frame)

    # Timed auto-save
    now = time.time()
    if autosave and saved_count < target and (now - last_capture_time) >= CAPTURE_INTERVAL:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')[:-3]           # HHMMSS standing for milliseconds
        filename = f"dataset/{sign}/{sign}_{saved_count:04d}_{timestamp}.jpg"
        cv2.imwrite(filename, frame)
        saved_count += 1
        last_capture_time = now

    # Overlay text on the display frame
    cv2.putText(
        display_frame,
        f"Sign: {sign} | Saved: {saved_count}/{target} | Autosave: {'ON' if autosave else 'OFF'}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )

    cv2.putText(
        display_frame,
        "Press A: toggle autosave | C: manual capture | Q: quit",
        (10, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1
    )

    # Display the frame
    cv2.imshow('Medical ASL Capture', frame)

    # Keyboard controls
    key = cv2.waitKey(30) & 0xFF        # Give it more time to load the frame
    if key == ord('a'):
        autosave = not autosave
        print(f"[INFO] Auto saved: {'ON' if autosave else 'OFF'}")
    elif key == ord('c'):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')[:-3]
        filename = f"dataset/{sign}/{sign}_{saved_count:04d}_{timestamp}.jpg"
        cv2.imwrite(filename, frame)
        saved_count += 1
    elif key == ord('q'):
        break

# Release resources
cam.release()
out.release()
cv2.destroyAllWindows()
print(f"Done! Saved {saved_count} images for {sign}")







