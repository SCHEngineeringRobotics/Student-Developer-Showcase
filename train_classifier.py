"""
Offline Medical ASL Emergency Translator
Train and evaluate a classifier on extracted hand landmarks.
Author: Kaylin Long
"""

import os
os.chdir("/Users/klong/Documents/Github/Student-Developer-Showcase")
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

CSV_PATH = "/Users/klong/Documents/Github/Student-Developer-Showcase/landmarks.csv"
MODEL_OUT = "/Users/klong/Documents/Github/Student-Developer-Showcase/asl_model.joblib"

print("CWD:", os.getcwd())
print("CSV exists:", os.path.exists(CSV_PATH))

df = pd.read_csv(CSV_PATH)
print("Dataset shape:", df.shape)
print("Label counts:\n", df["label"].value_counts())

x = df.drop(columns=["label"]).values
y = df["label"].values

x_train, x_test, y_train, y_test = train_test_split(
    x, y, test_size=0.2, random_state=42, stratify=y
)

clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(x_train, y_train)

y_pred = clf.predict(x_test)
acc = accuracy_score(y_test, y_pred)

print(f"Accuracy: {acc * 100:.2f}%")
print("\nClassification Report:\n", classification_report(y_test, y_pred))
print("\nConfusion Matrix:\n", confusion_matrix(y_test, y_pred, labels=clf.classes_))

joblib.dump(clf, MODEL_OUT)
print(f"\nModel saved to {MODEL_OUT}")