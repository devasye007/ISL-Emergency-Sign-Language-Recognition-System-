"""
emotion_engine.py — Facial emotion detection for ISL v2.
Uses MediaPipe Tasks API (modern) for feature extraction.
"""
from __future__ import annotations

import os
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core import base_options as base_options_module
from mediapipe import Image, ImageFormat
from pathlib import Path
from keras.models import load_model

# ── FaceMesh Landmarks Mapping ──────────────────────────────────────────────
# Indices are consistent between legacy and Tasks API
LEFT_EYE_TOP = 386
LEFT_EYE_BOTTOM = 374
RIGHT_EYE_TOP = 159
RIGHT_EYE_BOTTOM = 145
LEFT_BROW_TOP = 293
RIGHT_BROW_TOP = 63
MOUTH_LEFT = 61
MOUTH_RIGHT = 291
MOUTH_TOP = 13
MOUTH_BOTTOM = 14
NOSE_TIP = 1
CHIN = 152
LEFT_CHEEK = 234
RIGHT_CHEEK = 454

KEY_LANDMARKS = [
    LEFT_EYE_TOP, LEFT_EYE_BOTTOM,
    RIGHT_EYE_TOP, RIGHT_EYE_BOTTOM,
    LEFT_BROW_TOP, RIGHT_BROW_TOP,
    MOUTH_LEFT, MOUTH_RIGHT,
    MOUTH_TOP, MOUTH_BOTTOM,
    NOSE_TIP, CHIN,
    LEFT_CHEEK, RIGHT_CHEEK
]

EMOTION_LABELS = ["calm", "neutral", "distress", "fear", "pain"]
MODEL_PATH = Path("models/emotion_model.keras")
FACE_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
FACE_MODEL_PATH = "/tmp/face_landmarker.task"

class EmotionEngine:
    def __init__(self):
        self._ensure_model()
        
        base_options = base_options_module.BaseOptions(model_asset_path=FACE_MODEL_PATH)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.face_landmarker = vision.FaceLandmarker.create_from_options(options)
        
        self.ready = False
        self.model = None
        
        if MODEL_PATH.exists():
            try:
                self.model = load_model(MODEL_PATH)
                self.ready = True
                print(f"[EmotionEngine] Model loaded from {MODEL_PATH}")
            except Exception as e:
                print(f"[EmotionEngine] Error loading Keras model: {e}")
        else:
            print(f"[EmotionEngine] WARNING: Keras model not found at {MODEL_PATH}")

    def _ensure_model(self):
        if not os.path.exists(FACE_MODEL_PATH):
            import urllib.request
            print("[EmotionEngine] Downloading face landmarker task (~6 MB)...")
            urllib.request.urlretrieve(FACE_MODEL_URL, FACE_MODEL_PATH)

    def _dist(self, p1, p2):
        # Tasks API Landmarks have x, y, z as attributes
        return np.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2 + (p1.z - p2.z)**2)

    def extract_features(self, frame: np.ndarray) -> np.ndarray | None:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = Image(image_format=ImageFormat.SRGB, data=rgb)
        
        results = self.face_landmarker.detect(mp_image)
        if not results.face_landmarks:
            return None
        
        face_lms = results.face_landmarks[0]
        
        # 1. Base reference: Face Height
        face_height = self._dist(face_lms[NOSE_TIP], face_lms[CHIN])
        if face_height < 1e-6: return None
        
        # 2. Extract specific landmarks
        lms = [face_lms[idx] for idx in KEY_LANDMARKS]
        
        # 3. Compute 8 primary ratios
        eye_open_left = self._dist(face_lms[LEFT_EYE_TOP], face_lms[LEFT_EYE_BOTTOM]) / face_height
        eye_open_right = self._dist(face_lms[RIGHT_EYE_TOP], face_lms[RIGHT_EYE_BOTTOM]) / face_height
        brow_raise_left = (face_lms[LEFT_EYE_TOP].y - face_lms[LEFT_BROW_TOP].y) / face_height
        brow_raise_right = (face_lms[RIGHT_EYE_TOP].y - face_lms[RIGHT_BROW_TOP].y) / face_height
        mouth_open = self._dist(face_lms[MOUTH_TOP], face_lms[MOUTH_BOTTOM]) / face_height
        mouth_width = self._dist(face_lms[MOUTH_LEFT], face_lms[MOUTH_RIGHT]) / face_height
        eye_asymmetry = abs(eye_open_left - eye_open_right)
        brow_asymmetry = abs(brow_raise_left - brow_raise_right)
        
        primary_features = [
            eye_open_left, eye_open_right, brow_raise_left, brow_raise_right,
            mouth_open, mouth_width, eye_asymmetry, brow_asymmetry
        ]
        
        # 4. Compute 91 pairwise distances
        pairwise_dists = []
        for i in range(len(lms)):
            for j in range(i + 1, len(lms)):
                d = self._dist(lms[i], lms[j]) / face_height
                pairwise_dists.append(d)
                
        return np.array(primary_features + pairwise_dists, dtype=np.float32)

    def predict(self, frame: np.ndarray) -> dict | None:
        if not self.ready: return None
        features = self.extract_features(frame)
        if features is None: return None
        
        pred = self.model(features[np.newaxis], training=False).numpy()[0]
        top_idx = np.argmax(pred)
        emotion = EMOTION_LABELS[top_idx]
        confidence = float(pred[top_idx])
        
        return {
            "emotion": emotion,
            "confidence": confidence,
            "scores": {EMOTION_LABELS[i]: float(pred[i]) for i in range(len(EMOTION_LABELS))},
            "is_distressed": emotion in ["distress", "fear", "pain"] and confidence > 0.55
        }

    def draw_overlay(self, frame: np.ndarray, result: dict | None) -> np.ndarray:
        if result is None: return frame
        h, w = frame.shape[:2]
        px, py, pw, ph = w - 210, 10, 200, 100
        
        overlay = frame.copy()
        color = (0, 0, 255) if result["is_distressed"] else (0, 255, 0)
        cv2.rectangle(overlay, (px, py), (px + pw, py + ph), (20, 20, 20), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        cv2.rectangle(frame, (px, py), (px + pw, py + ph), color, 2)
        
        txt = f"{result['emotion'].upper()} ({result['confidence']*100:.0f}%)"
        cv2.putText(frame, txt, (px + 10, py + 25), 0, 0.5, (255, 255, 255), 1)
        
        for i, (lbl, score) in enumerate(result["scores"].items()):
            bar_w = int(score * 120)
            bar_y = py + 40 + (i * 12)
            cv2.rectangle(frame, (px + 60, bar_y), (px + 180, bar_y + 8), (50, 50, 50), -1)
            cv2.rectangle(frame, (px + 60, bar_y), (px + 60 + bar_w, bar_y + 8), color, -1)
            cv2.putText(frame, lbl[:3], (px + 10, bar_y + 8), 0, 0.35, (200, 200, 200), 1)
        return frame
