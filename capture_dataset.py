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
from datetime import datetime

# Select one of the 5 medical words
medical_words = ["PAIN", "ALLERGY", "WATER", "HEART", "BLODD"]

print("Available medical words:")
for i, word in enumerate(medical_words, 1):
    print(f"{i}. {word}")

choice = input("Enter medical word: ").strip().upper()

if choice.isdigit() and 1 <= int(choice) <= len(medical_words):
    sign = medical_words[int(choice) - 1]
elif choice in medical_words:
    sign = choice
else:
    print("Invalid choice. Defaulting to PAIN.")
    sign = "PAIN"

# Create a folder for saving frames
os.makedirs(f"dataset/{sign}", exist_ok=True)

# Open the default camera (Core logic from working test_cam.py)
cam = cv2.VideoCapture(0)
if not cam.isOpened():
    print("Error: Could not open webcamera.")
    exit()

# Get the default fram width and height
frame_width = int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Define the codec and create VideoWriter object
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(f'output_{sign}.mp4', fourcc, 20.0, (frame_width, frame_height))

saved_count = 0
target = 750                # Proposal requirement: 750 frames per medical sign
autosave = True
frame_counter = 0

print(f"\nCamera opened for: {sign}")
print("Press 'A' to toggle autosave, 'C' manual capture, 'Q' quit.")

# Main camera loop
while True:
    ret, frame = cam.read()
    if not ret:
        print("Error: Failed to read frame.")
        break

    # Flip horizontally so it looks like a mirror
    frame = cv2.flip(frame, 1)
    display_frame = frame.copy()

    # Write the frame to the backup video file
    out.write(frame)
    frame_counter += 1

    # Save still image frames automatically
    if autosave and saved_count < target and frame_counter % 5 == 0:
        filename = f"dataset/{sign}/{datetime.now().strftime('%H%M%S')}.jpg"
        cv2.imwrite(filename, frame)
        saved_count += 1

        # Overlay text on the display frame
        cv2.putText(
            display_frame,
            f"Sign: {sign} | Saved: {saved_count}/{target} | Autosave: {'ON' if autosave else 'OFF'}",
            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
        )
        cv2.putText(
            display_frame,
            "Press A: toggle autosave | C: manual capture | Q: quit",
            (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1
        )

        # Display the captured frame
        cv2.imshow('Medical ASL Capture', display_frame)

        # Keyboard controls
        key = cv2.waitKey(1) & 0xFF
        if key == ord('a'):
            autosave = not autosave
        elif key == ord('c'):
            filename = f"dataset/{sign}/{datetime.now().strftime('%H%M%S')}.jpg"
            cv2.imwrite(filename, frame)
            saved_count += 1
            print(f"Manually saved: {filename}")
        elif key == ord('q'):
            break

    # Release resources
    cam.release()
    out.release()
    cv2.destroyAllWindows()
    print(f"Done! Saved {saved_count} images for {sign}")







