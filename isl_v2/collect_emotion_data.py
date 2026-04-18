"""
collect_emotion_data.py — Utility to collect real facial emotion data using FaceMesh.
"""
import cv2
import csv
import time
import os
import numpy as np
from emotion_engine import EmotionEngine, EMOTION_LABELS

def collect_data():
    engine = EmotionEngine()
    cap = cv2.VideoCapture(0)
    
    os.makedirs("dataset_csv", exist_ok=True)
    
    print("\n--- ISL Emotion Data Collection ---")
    print("This script will cycle through emotions. Hold the expression for 5 seconds each.")
    
    for label in EMOTION_LABELS:
        print(f"\nUP NEXT: {label.upper()}")
        print("Prepare your expression... 3", end="\r"); time.sleep(1)
        print("Prepare your expression... 2", end="\r"); time.sleep(1)
        print("Prepare your expression... 1", end="\r"); time.sleep(1)
        
        data_points = []
        start_time = time.time()
        
        while time.time() - start_time < 5:
            ret, frame = cap.read()
            if not ret: break
            
            # Extract the 99-d vector
            features = engine.extract_features(frame)
            if features is not None:
                data_points.append(features)
            
            # Show progress
            cv2.putText(frame, f"RECORDING: {label.upper()}", (20, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.imshow("Data Collector", frame)
            cv2.waitKey(1)
            
        # Save to CSV
        csv_file = f"dataset_csv/emotion_{label}.csv"
        with open(csv_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerows(data_points)
        
        print(f"Saved {len(data_points)} samples to {csv_file}")
        
    cap.release()
    cv2.destroyAllWindows()
    print("\nCollection complete. You can now use these CSVs to improve the model.")

if __name__ == "__main__":
    collect_data()
