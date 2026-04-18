"""
predict_v2.py — OpenCV desktop fallback for the ISL v2 system.
Uses MediaPipe Tasks API (compatible with mediapipe >= 0.10).

Enhanced with edge-tts premium neural voices and Facial Emotion Fusion.

Run:  python predict_v2.py
Keys: e=English  h=Hindi  t=Tamil  q=Quit
"""
from __future__ import annotations

import json
import subprocess
import sys
import threading
import urllib.request
import os
import time
from collections import Counter, deque
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from keras.models import load_model
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core import base_options as base_options_module
from mediapipe import Image, ImageFormat

# Import clean speaker
from speaker import speak_nonblocking, kill_speech
from emotion_engine import EmotionEngine
from fusion_engine import fuse_signals


# ── Config ────────────────────────────────────────────────────────────────────
SEQUENCE_LEN = 15
SMOOTHING_WINDOW = 3
CONFIDENCE_THRESHOLD = 0.20 # TODO: Raise back to 0.55 later
HIGH_CONFIDENCE_THRESHOLD = 0.85
FEATURES = 126
MODEL_PATH = Path("models/isl_lstm_model.keras")
LABELS_PATH = Path("models/labels.json")
LOG_PATH = Path("logs/detections.log")

HAND_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
HAND_MODEL_PATH = "/tmp/hand_landmarker.task"

SPEECH_COOLDOWN = 3.5

# ── Multilingual message maps ─────────────────────────────────────────────────
MESSAGES: dict = {
    "en": {
        "call_ambulance":  "Please call an ambulance immediately.",
        "call_police":     "Please call the police, it's an emergency.",
        "fire_emergency":  "There is a fire emergency, please evacuate immediately.",
        "i_am_in_pain":    "I am in severe pain and need medical assistance.",
        "i_need_water":    "I am very thirsty, please give me some water.",
        "please_help_me":  "Please help me immediately.",
        "women_help":      "I am a woman in danger and need protection right now.",
        "family_help":     "Please contact my family members immediately.",
    },
    "hi": {
        "call_ambulance":  "कृपया तुरंत एम्बुलेंस बुलाइए।",
        "call_police":     "कृपया तुरंत पुलिस बुलाइए, यह एक आपात स्थिति है।",
        "fire_emergency":  "आग लग गई है, कृपया तुरंत यहाँ से निकलें।",
        "i_am_in_pain":    "मुझे बहुत तेज दर्द हो रहा है और डॉक्टरी सहायता चाहिए।",
        "i_need_water":    "मुझे बहुत प्यास लगी है, कृपया थोड़ा पानी दें।",
        "please_help_me":  "कृपया तुरंत मेरी मदद कीजिए।",
        "women_help":      "मैं एक महिला हूँ और खतरे में हूँ, मुझे अभी सुरक्षा चाहिए।",
        "family_help":     "कृपया मेरे परिवार के सदस्यों से तुरंत संपर्क करें।",
    },
    "ta": {
        "call_ambulance":  "தயவுசெய்து உடனே ஆம்புலன்ஸ் அழைக்கவும்।",
        "call_police":     "உடனடியாக காவல்துறையை அழைக்கவும், இது ஒரு அவசரநிலை.",
        "fire_emergency":  "தீ விபத்து ஏற்பட்டுள்ளது, தயவுசெய்து உடனடியாக வெளியேறவும்.",
        "i_am_in_pain":    "எனக்கு கடுமையான வலி உள்ளது, மருத்துவ உதவி தேவை.",
        "i_need_water":    "எனக்கு மிகவும் தாகமாக இருக்கிறது, தயவுசெய்து தண்ணீர் தரவும்.",
        "please_help_me":  "தயவுசெய்து உடனே எனக்கு உதவுங்கள்.",
        "women_help":      "நான் ஆபத்தில் இருக்கும் ஒரு பெண், எனக்கு இப்போது பாதுகாப்பு தேவை.",
        "family_help":     "தயவுசெய்து என் குடும்பத்தினரை உடனடியாக தொடர்புகொள்ளவும்.",
    },
}

HELPLINES = {
    "call_ambulance": "102",
    "call_police":    "100",
    "fire_emergency": "101",
    "women_help":     "1091",
}

HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),
    (0,5),(5,6),(6,7),(7,8),
    (5,9),(9,10),(10,11),(11,12),
    (9,13),(13,14),(14,15),(15,16),
    (13,17),(17,18),(19,19),(19,20),
    (0,17),
]


# ── Helpers ───────────────────────────────────────────────────────────────────
def get_message(label: str, language: str) -> str:
    return MESSAGES.get(language, MESSAGES["en"]).get(label, label.replace("_", " "))


def pad_landmarks(landmarks: list) -> np.ndarray:
    arr = np.array(landmarks, dtype=np.float32)
    if arr.shape[0] < FEATURES:
        arr = np.concatenate([arr, np.zeros(FEATURES - arr.shape[0], dtype=np.float32)])
    elif arr.shape[0] > FEATURES:
        arr = arr[:FEATURES]
    return arr


def append_log(label: str, confidence: float, language: str) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().isoformat(timespec="seconds")
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"{ts} | {label} | conf={confidence:.4f} | lang={language}\n")


def ensure_hand_model() -> str:
    if not os.path.exists(HAND_MODEL_PATH):
        print("[predict_v2] Downloading hand landmarker model (~2 MB)…")
        urllib.request.urlretrieve(HAND_MODEL_URL, HAND_MODEL_PATH)
        print("[predict_v2] Download complete.")
    return HAND_MODEL_PATH


def draw_connections(frame: np.ndarray, lm_list: list, connections: list) -> None:
    h, w = frame.shape[:2]
    pts = [(int(lm.x * w), int(lm.y * h)) for lm in lm_list]
    for c in connections:
        if c[0] < len(pts) and c[1] < len(pts):
            cv2.line(frame, pts[c[0]], pts[c[1]], (96, 165, 250), 2)
    for pt in pts:
        cv2.circle(frame, pt, 4, (255, 255, 255), -1)


def draw_overlay(frame: np.ndarray, label: str, confidence: float,
                 top3: list, language: str, buf_len: int, fusion: dict | None) -> None:
    h, w = frame.shape[:2]
    
    # 1. Gesture Label
    cv2.putText(frame, label.replace("_", " ").title(),
                (20, 38), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 100), 2)
    
    # 2. Gesture Confidence Bar
    bar_x, bar_y, bar_w, bar_h = 20, 55, 300, 15
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (60, 60, 60), -1)
    fill = int(bar_w * min(confidence, 1.0))
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + fill, bar_y + bar_h), (0, 160, 200), -1)
    cv2.putText(frame, f"Gesture: {confidence * 100:.0f}%",
                (bar_x + bar_w + 8, bar_y + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (220, 220, 220), 1)

    # 3. Fused Confidence Bar (Larger, in the center bottom)
    if fusion:
        f_conf = fusion["fused_confidence"]
        fb_w, fb_h = 400, 20
        fb_x, fb_y = (w - fb_w) // 2, h - 60
        cv2.rectangle(frame, (fb_x, fb_y), (fb_x + fb_w, fb_y + fb_h), (40, 40, 40), -1)
        f_fill = int(fb_w * min(f_conf, 1.0))
        # Severity Color
        sev_color = (0, 255, 255) # Yellow (Medium)
        if fusion["severity"] == "CRITICAL": sev_color = (0, 0, 255) # Red
        elif fusion["severity"] == "HIGH": sev_color = (0, 165, 255) # Orange
        
        cv2.rectangle(frame, (fb_x, fb_y), (fb_x + f_fill, fb_y + fb_h), sev_color, -1)
        cv2.putText(frame, f"FUSED STRENGTH: {f_conf*100:.0f}% ({fusion['severity']})",
                    (fb_x, fb_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    if label in HELPLINES:
        cv2.putText(frame, f"Helpline: {HELPLINES[label]}",
                    (20, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 80, 255), 2)
        
    for i, (lbl, conf) in enumerate(top3):
        cv2.putText(frame, f"{i+1}. {lbl.replace('_',' ').title()} {conf*100:.1f}%",
                    (20, h - 110 + i * 26), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (210, 210, 210), 1)
                    
    cv2.putText(frame,
                f"Lang: {language.upper()}  Buffer: {buf_len}/{SEQUENCE_LEN}  q=quit e/h/t=lang",
                (20, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (130, 130, 130), 1)


# ── Threaded inference worker ─────────────────────────────────────────────────
class InferenceWorker:
    def __init__(self, model, labels: list):
        self._model = model
        self._labels = labels
        self._lock = threading.Lock()
        self._busy = False
        self.result: tuple | None = None

    def submit(self, sequence: np.ndarray) -> None:
        with self._lock:
            if self._busy: return
            self._busy = True
        t = threading.Thread(target=self._run, args=(sequence.copy(),), daemon=True)
        t.start()

    def _run(self, sequence: np.ndarray) -> None:
        try:
            print(f"[Python Checkpoint] Running model.predict() on shape {sequence.shape}")
            pred = self._model(sequence, training=False).numpy()[0]
            top_idxs = np.argsort(pred)[::-1][:3]
            top3 = [(self._labels[i], float(pred[i])) for i in top_idxs]
            top_label, confidence = top3[0]
            print(f"[Python Checkpoint] Prediction: {top_label} | Confidence: {confidence:.4f}")
            self.result = (top_label, confidence, top3)
        except Exception as e:
            print(f"[InferenceWorker] Error: {e}", file=sys.stderr)
        finally:
            with self._lock: self._busy = False


# ── Main loop ─────────────────────────────────────────────────────────────────
def main() -> None:
    if not MODEL_PATH.exists() or not LABELS_PATH.exists():
        raise FileNotFoundError("Run train_model_v2.py first.")

    print("[predict_v2] Loading ISL model…")
    model = load_model(MODEL_PATH)
    labels: list = json.loads(LABELS_PATH.read_text(encoding="utf-8"))

    dummy = np.zeros((1, SEQUENCE_LEN, FEATURES), dtype=np.float32)
    model(dummy, training=False)
    
    emotion_engine = EmotionEngine()
    hand_model_path = ensure_hand_model()
    hand_options = vision.HandLandmarkerOptions(
        base_options=base_options_module.BaseOptions(model_asset_path=hand_model_path),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=2,
    )
    hand_landmarker = vision.HandLandmarker.create_from_options(hand_options)
    worker = InferenceWorker(model, labels)

    sequence_buffer: deque = deque(maxlen=SEQUENCE_LEN)
    prediction_buffer: deque = deque(maxlen=SMOOTHING_WINDOW)
    detection_counts: dict[str, int] = {}
    
    language = "en"
    last_confirmed_label: str | None = None
    last_speech_time = 0
    display_label = "Waiting…"
    top3: list = []
    confidence = 0.0
    fusion = None
    flash_end_time = 0

    cap = cv2.VideoCapture(0)
    print("[predict_v2] Ready. Starting camera…")

    while True:
        ret, frame = cap.read()
        if not ret: break

        frame = cv2.flip(frame, 1)
        
        # ── 1. Emotion Detection (Every frame) ──────────────────────────
        emotion_result = emotion_engine.predict(frame)
        frame = emotion_engine.draw_overlay(frame, emotion_result)
        
        # ── 2. Gesture Detection (Hand Landmarks) ───────────────────────
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = Image(image_format=ImageFormat.SRGB, data=rgb)
        detection = hand_landmarker.detect(mp_image)

        raw: list = []
        if detection.hand_landmarks:
            for hand_lms in detection.hand_landmarks:
                for lm in hand_lms:
                    raw.extend([lm.x, lm.y, lm.z])
                draw_connections(frame, hand_lms, HAND_CONNECTIONS)

        sequence_buffer.append(pad_landmarks(raw))
        if len(sequence_buffer) == SEQUENCE_LEN:
            print(f"[Python Checkpoint] Sequence buffer hit {SEQUENCE_LEN} frames")
            worker.submit(np.array(sequence_buffer, dtype=np.float32)[np.newaxis])

        # ── 3. Signal Fusion & Result Processing ────────────────────────
        if worker.result is not None:
            top_label, confidence, top3 = worker.result
            worker.result = None

            current_time = time.time()
            cooldown_passed = (current_time - last_speech_time) > SPEECH_COOLDOWN

            # Determine if we should check for alert based on smoothing/confidence
            confirmed = False
            if confidence >= HIGH_CONFIDENCE_THRESHOLD:
                confirmed = True
            elif confidence >= CONFIDENCE_THRESHOLD:
                prediction_buffer.append(top_label)
                counts = Counter(prediction_buffer)
                majority_label, majority_count = counts.most_common(1)[0]
                if majority_count >= SMOOTHING_WINDOW and majority_label == top_label:
                    confirmed = True
            
            if confirmed and (top_label != last_confirmed_label or cooldown_passed):
                # Apply Signal Fusion
                cnt = detection_counts.get(top_label, 0)
                fusion = fuse_signals(top_label, confidence, emotion_result, cnt)
                
                if fusion["should_alert"]:
                    display_label = top_label
                    kill_speech()
                    speak_nonblocking(get_message(top_label, language), language)
                    last_speech_time = current_time
                    append_log(top_label, confidence, language)
                    last_confirmed_label = top_label
                    detection_counts[top_label] = cnt + 1
                    
                    if "CONFIRMED DISTRESS" in fusion["flags"]:
                        flash_end_time = current_time + 1.0
                else:
                    display_label = f"Suppressed ({fusion['emotion']})"

            elif confidence < CONFIDENCE_THRESHOLD:
                display_label = "Uncertain"
                prediction_buffer.append("uncertain")
                if all(x == "uncertain" for x in prediction_buffer):
                    last_confirmed_label = None

        # ── 4. Rendering & Visual Feedback ──────────────────────────────
        draw_overlay(frame, display_label, confidence, top3, language, len(sequence_buffer), fusion)
        
        # Distress Flash
        if time.time() < flash_end_time:
            cv2.rectangle(frame, (0,0), (frame.shape[1], frame.shape[0]), (0, 0, 255), 15)

        cv2.imshow("ISL Emergency Recognition v2 + Emotion Fusion", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"): break
        elif key == ord("e"): language = "en"; last_confirmed_label = None
        elif key == ord("h"): language = "hi"; last_confirmed_label = None
        elif key == ord("t"): language = "ta"; last_confirmed_label = None

    hand_landmarker.close()
    kill_speech()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
