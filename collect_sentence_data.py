import cv2
import mediapipe as mp
import csv
import os
import time

# -------- ENTER LABEL --------
LABEL = input("Enter sentence label (i_need_water / please_help_me / i_am_in_pain): ").strip()

DATASET_PATH = "dataset_csv"
os.makedirs(DATASET_PATH, exist_ok=True)

csv_file = f"{DATASET_PATH}/{LABEL}.csv"

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

SAVE_INTERVAL = 3  #  SAVE EVERY 3 SECONDS
last_save_time = time.time()

with mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
) as hands, open(csv_file, mode='a', newline='') as f:

    writer = csv.writer(f)

    print("Auto saving every 3 seconds...")
    print("Press Q to quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        all_landmarks = []

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:

                hand_points = []
                for lm in hand_landmarks.landmark:
                    hand_points.extend([lm.x, lm.y, lm.z])

                all_landmarks.extend(hand_points)

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

        # -------- FORCE FIXED 126 LENGTH --------
        if len(all_landmarks) == 63:
            all_landmarks.extend([0]*63)

        if len(all_landmarks) > 126:
            all_landmarks = all_landmarks[:126]

        if len(all_landmarks) < 126:
            all_landmarks.extend([0]*(126 - len(all_landmarks)))

        # -------- AUTO SAVE --------
        current_time = time.time()
        if current_time - last_save_time >= SAVE_INTERVAL:
            if len(all_landmarks) == 126:
                writer.writerow(all_landmarks)
                f.flush()   # FORCE SAVE
                print("✅ Sample saved (126 values)")
                last_save_time = current_time

        # -------- DISPLAY --------
        hand_count = len(result.multi_hand_landmarks) if result.multi_hand_landmarks else 0

        cv2.putText(frame, f"Label: {LABEL}", (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        cv2.putText(frame, f"{hand_count} Hands Detected", (10, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        cv2.imshow("ISL Sentence Data Collection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()