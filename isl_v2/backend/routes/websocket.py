from __future__ import annotations

import json
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from collections import deque
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pathlib import Path
import numpy as np
import tensorflow as tf
from keras.models import load_model

from backend.services.sentence_service import get_all_sentences, get_sentence
from backend.services.severity_service import get_severity
from speaker import speak_nonblocking, kill_speech
from backend.rag.retriever import retriever
from emotion_engine import EmotionEngine, EMOTION_LABELS
from fusion_engine import fuse_signals

router = APIRouter()

# ── Tuning constants ────────────────────────────────────────────────────────
SEQUENCE_LEN = 15
FEATURES = 126
HIGH_CONFIDENCE_THRESHOLD = 0.85
LOW_CONFIDENCE_THRESHOLD = 0.20 # TODO: Raise back to 0.60 later
CONFIDENCE_CHANGE_MIN = 0.05
SPEECH_COOLDOWN = 3.5

ROOT_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT_DIR / "models" / "isl_lstm_model.keras"
LABELS_PATH = ROOT_DIR / "models" / "labels.json"
EMOTION_MODEL_PATH = ROOT_DIR / "models" / "emotion_model.keras"

_model = None
_labels: list[str] = []
_emotion_engine = None
_executor = ThreadPoolExecutor(max_workers=4)


@router.on_event("startup")
def load_assets():
    global _model, _labels, _emotion_engine
    if not MODEL_PATH.exists() or not LABELS_PATH.exists():
        print("[Backend] ERROR: Model or labels file not found!")
        return

    _model = load_model(MODEL_PATH)
    with open(LABELS_PATH, "r") as f:
        _labels = json.load(f)

    # Warm-up Hand Model
    dummy = tf.constant(np.zeros((1, SEQUENCE_LEN, FEATURES), dtype=np.float32))
    _model(dummy, training=False)
    
    # Init Emotion Engine
    _emotion_engine = EmotionEngine()
    if _emotion_engine.ready:
        # Warm-up Emotion Model
        dummy_em = tf.constant(np.zeros((1, 99), dtype=np.float32))
        _emotion_engine.model(dummy_em, training=False)
        print("[Backend] Emotion model warmed up.")
    
    print(f"[Backend] Assets ready. Labels: {_labels}")


@router.get("/emotion-status")
async def get_emotion_status():
    return {
        "ready": _emotion_engine.ready if _emotion_engine else False,
        "model_path": str(EMOTION_MODEL_PATH),
        "classes": EMOTION_LABELS
    }


def _normalize(raw: list) -> np.ndarray:
    arr = np.array(raw, dtype=np.float32)
    n = arr.shape[0]
    if n < FEATURES:
        arr = np.concatenate([arr, np.zeros(FEATURES - n, dtype=np.float32)])
    elif n > FEATURES:
        arr = arr[:FEATURES]
    return arr


def _run_inference(sequence_np: np.ndarray) -> tuple:
    print(f"[Python Checkpoint] Running inference on shape {sequence_np.shape}")
    tensor = tf.constant(sequence_np)
    pred = _model(tensor, training=False).numpy()[0]
    idx = int(np.argmax(pred))
    label, confidence = _labels[idx], float(pred[idx])
    print(f"[Python Checkpoint] Gesture: {label} ({confidence:.4f})")
    return label, confidence


def _run_emotion_inference(features: list) -> dict | None:
    if not _emotion_engine or not _emotion_engine.ready:
        return None
    
    feat_arr = np.array(features, dtype=np.float32)
    if feat_arr.shape[0] != 99:
        return None
        
    pred = _emotion_engine.model(feat_arr[np.newaxis], training=False).numpy()[0]
    top_idx = np.argmax(pred)
    emotion = EMOTION_LABELS[top_idx]
    confidence = float(pred[top_idx])
    
    return {
        "emotion": emotion,
        "confidence": confidence,
        "scores": {EMOTION_LABELS[i]: float(pred[i]) for i in range(len(EMOTION_LABELS))},
        "is_distressed": emotion in ["distress", "fear", "pain"] and confidence > 0.55
    }


@router.websocket("/ws")
async def websocket_predict(websocket: WebSocket):
    await websocket.accept()

    if _model is None:
        await websocket.close(code=1011, reason="Model not loaded")
        return

    loop = asyncio.get_event_loop()
    buf: deque[np.ndarray] = deque(maxlen=SEQUENCE_LEN)
    detection_counts: dict[str, int] = {}
    
    last_label: str | None = None
    last_confidence: float = 0.0
    last_speech_time = 0.0
    last_spoken_label: str | None = None

    try:
        while True:
            data = await websocket.receive_json()
            raw = data.get("landmarks", [])
            emotion_features = data.get("emotion_features")
            language = data.get("language", "en")

            if not raw:
                continue

            buf.append(_normalize(raw))
            if len(buf) < SEQUENCE_LEN:
                continue
            
            print(f"[Python Checkpoint] Backend buffer hit {SEQUENCE_LEN} frames")

            # ── Gesture & Emotion Inference ──────────────────────────────
            sequence_np = np.array(buf, dtype=np.float32)[np.newaxis]
            
            # Run both in executor to keep loop free
            label, confidence = await loop.run_in_executor(
                _executor, _run_inference, sequence_np
            )
            
            emotion_result = None
            if emotion_features:
                emotion_result = await loop.run_in_executor(
                    _executor, _run_emotion_inference, emotion_features
                )

            # ── Gate logic ───────────────────────────────────────────────
            is_high_conf = confidence >= HIGH_CONFIDENCE_THRESHOLD
            label_changed = label != last_label
            conf_shifted = abs(confidence - last_confidence) >= CONFIDENCE_CHANGE_MIN
            low_conf_ok = confidence >= LOW_CONFIDENCE_THRESHOLD

            should_send = (
                is_high_conf or 
                (low_conf_ok and label_changed) or 
                (low_conf_ok and conf_shifted)
            )

            if should_send:
                last_label = label
                last_confidence = confidence
                
                # ── Signal Fusion ─────────────────────────────────────────
                cnt = detection_counts.get(label, 0)
                fusion = fuse_signals(label, confidence, emotion_result, cnt)
                
                if fusion["should_alert"]:
                    now = time.time()
                    cooldown_over = (now - last_speech_time) > SPEECH_COOLDOWN
                    new_trigger = label != last_spoken_label
                    
                    if new_trigger or cooldown_over:
                        kill_speech()
                        text_to_speak = get_sentence(label, language)
                        speak_nonblocking(text_to_speak, language)
                        last_speech_time = now
                        last_spoken_label = label
                        detection_counts[label] = cnt + 1

                # ── Response ─────────────────────────────────────────────
                payload = {
                    "gesture": label,
                    "confidence": round(confidence, 4),
                    "timestamp": datetime.now().isoformat(),
                    "rag_advice": retriever.get_emergency_advice(label),
                    "fusion": fusion
                }
                payload.update(get_all_sentences(label))
                await websocket.send_json(payload)

    except WebSocketDisconnect:
        pass
