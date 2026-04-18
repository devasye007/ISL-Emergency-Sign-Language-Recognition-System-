import argparse
import csv
import math
import os
import time
from pathlib import Path

import cv2
import mediapipe as mp


DATASET_PATH = Path("dataset_csv")
FEATURES = 126
SAVE_INTERVAL = 1.0


def count_existing_samples(csv_path):
    if not csv_path.exists():
        return 0

    with open(csv_path, newline="", encoding="utf-8") as f:
        return sum(1 for _ in csv.reader(f))


def normalize_landmarks(landmarks):
    if len(landmarks) == 63:
        landmarks.extend([0.0] * 63)

    if len(landmarks) > FEATURES:
        landmarks = landmarks[:FEATURES]

    if len(landmarks) < FEATURES:
        landmarks.extend([0.0] * (FEATURES - len(landmarks)))

    return landmarks


def main():
    parser = argparse.ArgumentParser(description="Collect ISL emergency gesture landmarks.")
    parser.add_argument("--label", required=True, help="Gesture label, for example call_ambulance")
    args = parser.parse_args()

    DATASET_PATH.mkdir(parents=True, exist_ok=True)
    csv_path = DATASET_PATH / f"{args.label}.csv"
    total_before = count_existing_samples(csv_path)
    session_count = 0
    flash_until = 0.0

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    cap = cv2.VideoCapture(0)
    next_save_time = time.time() + SAVE_INTERVAL

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    ) as hands, open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb)

            landmarks = []
            if result.multi_hand_landmarks:
                for hand_landmarks in result.multi_hand_landmarks:
                    for lm in hand_landmarks.landmark:
                        landmarks.extend([lm.x, lm.y, lm.z])
                    mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            landmarks = normalize_landmarks(landmarks)

            now = time.time()
            seconds_left = max(0, math.ceil(next_save_time - now))

            if now >= next_save_time and len(landmarks) == FEATURES:
                writer.writerow(landmarks)
                f.flush()
                session_count += 1
                flash_until = now + 0.18
                next_save_time = now + SAVE_INTERVAL

            if now < flash_until:
                overlay = frame.copy()
                cv2.rectangle(overlay, (0, 0), (frame.shape[1], frame.shape[0]), (0, 180, 0), -1)
                frame = cv2.addWeighted(overlay, 0.18, frame, 0.82, 0)

            total_count = total_before + session_count
            cv2.putText(frame, f"Label: {args.label}", (16, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.putText(frame, f"Session Samples: {session_count}", (16, 68), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Total CSV Samples: {total_count}", (16, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Saving in: {seconds_left}", (16, 132), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv2.putText(frame, "Press Q to quit", (16, frame.shape[0] - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

            cv2.imshow("ISL v2 Data Collection", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
