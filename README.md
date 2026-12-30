# 👋 Offline Medical ASL Emergency Translator

**Author:** Kaylin Long

**Project Branch:** `2026-KLong-FinalProject`

**Repository:** `SCHenginerringRobotics/Student-Developer-Showcase`

---

## Author & Contributions

**Kaylin Long** - Project design, dataset capture pipeline, MediaPipe Tasks API landmark extraction, RandomForest training, real-time recognition UI, TTS integration, evaluation, and documentation. 

This repository contains my rewritten pipeline for the 5 medical ASL signs. The original open-source repository was used as a starting reference; the current code, dataset workflow, model, and live interface are my own work for this project. 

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

## 🚀 How to Run

``` bash
pip install opencv-python mediapipe scilit-learn pandas joblib numpy

python capture_dataset.py
python extract_landmarks.py
python train_classifier.py
python predict_asl_live.py