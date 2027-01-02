# 👋 Offline Medical ASL Emergency Translator

**Author:** Kaylin Long

**Project Branch:** `2026-KLong-FinalProject`

**Repository:** `SCHenginerringRobotics/Student-Developer-Showcase`

---

## Author & Contributions

**Kaylin Long** - Project design, dataset capture pipeline, MediaPipe Tasks API landmark extraction, RandomForest training, real-time recognition UI, TTS integration, evaluation, and documentation. 

This repository contains my rewritten pipeline for the 5 medical ASL signs. The original open-source repository was used as a starting reference; the current code, dataset workflow, model, and live interface are author's own work for this project. 

---

### Attribution & Originality Notice 

This project was inspired by and initially based on:

- Isnarjr / ASl-Sign-Recognition
    https://github.com/Isnarjr/ASL-Sign-Recognition

The original MediaPipe `mp.solutions` + Keras code was deprecated and incompatible with the current Python 3.14 / MediaPupe 1.3.0 environment. The current OpenCV + MediaPipe Tasks API + RandomForest pipeline was rewritten for the five medical emergency signs.

The original Isnarjr/ASL-Sign-Recognition repository is licensed under the MIT License. The repository-level `LICENSE` file from `SCHengineeringRobotics/Student-Developer-Showcase` is preserved as-is.

## 🌟 Overview

The **Offline Medical ASL Emergency Translator** is a privacy-first, local computer-vision prototype designed to recognize five critical medical American Sign Language (ASL) signs for emergency triage:

**PAIN**    
**ALLERGY**  
**WATER**   
**HEART**  
**BLOOD**

The system runs entirely on a laptop webcam using OpenCV, the MediaPipe Tasks API (`HandLandmarker`), and a scikit-learn RandomForest classifier. No video frames, hand landmarks, or patient-related data are sent to the cloud.

---

### Medical Vocabulary

| Sign | Medical Meaning | ASL Handshape / Movement Description |
|---|---|---|
| **PAIN** | Patient is in pain | Raise both hands in front of the chest, about a forearm away from the body. Extend both index finders and point them toward each other with a gap of about one finger-width between the fingertips; keep the other fingers curled. Gently twist/rotate the wrists inward and outward to indicate pain. After completing the sign, lower both hands. |
| **ALLERGY** | Allergic reaction | The dominant index finger touches the nose, the non-dominant hand then meets it at the same position, and both hands slide downward toward the shoulder area. Pull both hands apart horizontally to the sides. After completing the sign, lower both hands. |
| **WATER** | Needs water | Raise one hand near the chin/mouth in a "W" handshape: index, middle, and ring fingers extended with a small natural gap of about one finger-width between them; thumb holds the pinky. Tap or slightly touch the fingertips near the chin/mouth once or twice with a small movement. After completing the sign, lower the hand. |
| **HEART** |Heart / chest issue | Raise the dominant hand to the left chest/heart area, a few finger-width away from the chest. Keep the fingers together or slightly curved, and lightly tap or trace over the left chest/heart area once or twice. After completing the sign, lower the hand. |
| **BLOOD** | Bleeding / blood | Raise the dominant hand near the chin with four fingers held together and the thumb tuched in. The non-dominant hand stays in the same position behind the dominant hand. The dominant hand then moves downward in front of the other hand while the four fingers wiggle downard, resembling falling blood. After completing thesign, lower both hands. |

---

## 💡Motivation

In emergency departments, deaf and hard-of-hearing patients can face significant communication delays when a human interpreter is not immediately available. Cloud-based ASL translation applications raise concerns and often fail in low-connectivity environments. 

This project investigates whether a low-cost, offline prototype can support urgent communication for a small, high-priority medical vocabulary. 

---

## ⚙️ Technical Pipeline

### 1. 🗂 Dataset Capture - `capture_dataset.py`

- Captures webcam frames for 5 target signs.
- Target: 750 frames per sign. 
- Timed auto-save every 0.5 seconds using `time.time()`.
- Millisecond timestamp filenames prevent overwrites.
- Keyboard controls:
    - `A` - toggle autosave
    - `C` - manual capture
    - `Q` - safe exit
- Saves images to `dataset/{sign}/` ad optional backup video `output_{sign}.mp4`.

### 2. 🔧 Hand Landmark Extraction - `extract_landmarks.py`

- Uses MediaPipe Tasks API `HandLandmarker`.
- Supports up to **2 hands**.
- Extracts 21 landmarks * 3 coordinates (x, y, z) per hand.
- Feature vector: **126 features** (two hands, zero-padded if only one hand is detected).
- Skips frames with no detected hand. 
- Output: `landmarks.csv` (`label` + 126 features).

### 3. 🔩 Classifier Training = `train_classifier.py`

- RandomForest classifier (100 trees).
- Stratified 80/20 train/test split.
- Evaluates accuracy, precision, recall, F1, and confusion matrix.
- Saves trained model to `asl_model.joblib`.

### 4. 📸 Real-Time Recognition - `predict_asl_live.py`

- MediaPipe `LIVE_STREAM` asynchronous hand detection. 
- Two-hand 126-feature input matching the trained model.
- Displays recognized sign and confidence percentage.
- Color-coded alert banner:
    - **Red** - high-priority signs: PAIN, HEART, BLOOD, ALLERGY
    - **Yellow** - general need: WATER
  - macOS text-to-speech (`say`) voice output after confirmation. 
  - 4-frame confirmation and confidence threshold (≥ 0.70) reduce false triggers.
  - 3-second TTS cooldown prevents repeated announcements. 
  - Press `Q` to exit.

---

## Current Results

| Metric | Value |
| --- | --- |
| Target signs | 5 (PAIN, ALLERGY, WATER, HEART, BLOOD) |
| Valid landmark sample | 1,159 |
| No-hand samples | 1,159 |
| No-hand frames skipped | 1,079 |
| Offline RandomForest test accuracy | **97.38%** |
| Real-time prototype | Working: two-hand landmarks, percentage display, color alert banner, TTS|

> Note: 97.38% is the offline test accuracy on extracted landmark data. Real-time webcam accuracy is lower due to lighting, distance, and pose variation.

---

### Informal Real-Time Self-Test

**Setup:**
- Real-time webcam test using `predict_asl_live.py`.
- Tested the 5 target signs: PAIN, ALLERGY, WATER, HEART, BLOOD.
- Each sign was tested 5 times under bright light and 5 times under dim light. 
- A sign was counted as recognized when the live UI displayed the correct label with confidence ≥ 0.70 and TTS confirmed. 

**Results:**
- Bright vs. dim lighting showed no major accuracy difference in this test. 
- PAIN, ALLERGY, WATER, and HEART were recognized quickly and accurately in all tested trials. 
- BLOOD was also recognized correctly, but confirmation was slower because its confidence occasionally stayed below the 0.70 threshold.
- Overall, all 5 signs were correctly recognized in this informal test. 

---

## 🚀 How to Run

``` bash
pip install opencv-python mediapipe scilit-learn pandas joblib numpy

python capture_dataset.py
python extract_landmarks.py
python train_classifier.py
python predict_asl_live.py