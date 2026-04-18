from __future__ import annotations

"""
fusion_engine.py — Multimodal signal fusion for ISL v2.
Combines gesture detection and facial emotion to determine final severity and alert state.
"""

def fuse_signals(
    gesture_label: str,
    gesture_confidence: float,
    emotion_result: dict | None,
    detection_count: int
) -> dict:
    # 1. Base severity from gesture alone
    severity_map = {
        "call_ambulance": "CRITICAL",
        "fire_emergency": "CRITICAL",
        "women_help":     "CRITICAL",
        "call_police":    "HIGH",
        "i_am_in_pain":   "HIGH",
        "i_need_water":   "MEDIUM",
        "please_help_me": "MEDIUM",
        "family_help":    "HIGH"
    }
    
    base_severity = severity_map.get(gesture_label, "MEDIUM")
    final_severity = base_severity
    flags = []
    notes = []
    
    # 2. Emotion modifiers
    if emotion_result is None:
        notes.append("No face detected — gesture-only mode")
    else:
        emotion = emotion_result["emotion"]
        emotion_conf = emotion_result["confidence"]
        
        if emotion_result["is_distressed"]:
            if final_severity == "MEDIUM":
                final_severity = "HIGH"
            elif final_severity == "HIGH":
                final_severity = "CRITICAL"
            elif final_severity == "CRITICAL":
                flags.append("CONFIRMED DISTRESS")
            notes.append(f"Distress detected ({emotion}) — upgrading severity")
            
        elif emotion in ["calm", "neutral"] and gesture_confidence < 0.75:
            # Downgrade logic
            if final_severity == "CRITICAL":
                final_severity = "HIGH"
            elif final_severity == "HIGH":
                final_severity = "MEDIUM"
            notes.append("Calm expression may indicate accidental trigger — downgrading severity")

    # 3. Persistence logic
    if detection_count >= 3 and emotion_result and emotion_result["is_distressed"]:
        final_severity = "CRITICAL"
        flags.append("REPEAT SIGNAL + DISTRESS")

    # 4. Compute fused confidence
    if emotion_result:
        fused_confidence = (gesture_confidence * 0.65) + (emotion_result["confidence"] * 0.35)
    else:
        fused_confidence = gesture_confidence

    # 5. Alert Trigger logic
    # (True if fused_confidence > 0.55 AND severity != "MEDIUM" OR detection_count >= 2)
    should_alert = (fused_confidence > 0.55 and final_severity != "MEDIUM") or (detection_count >= 2)

    return {
        "gesture": gesture_label,
        "gesture_confidence": round(gesture_confidence, 4),
        "emotion": emotion_result["emotion"] if emotion_result else "unknown",
        "emotion_confidence": round(emotion_result["confidence"], 4) if emotion_result else 0.0,
        "fused_confidence": round(fused_confidence, 4),
        "severity": final_severity,
        "flags": flags,
        "notes": notes,
        "should_alert": should_alert
    }
