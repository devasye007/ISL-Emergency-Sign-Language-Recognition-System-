# ISL Emergency Sign Language Recognition System v2
## Multi-Modal Signal Fusion & RAG-Assisted Dashboard

Real-time Indian Sign Language (ISL) emergency gesture detection system enhanced with **Facial Emotion Recognition**, **Neural Voice Synthesis**, and **Retrieval-Augmented Generation (RAG)** for critical assistance.

The camera runs entirely inside the browser or through a native desktop fallback.

---

## 🌟 Key Features

- **Multi-Modal Signal Fusion**: Detects 8 ISL emergency gestures using MediaPipe Hands + LSTM, fused with real-time **Facial Emotion Detection** (FaceMesh) to determine alert severity and eliminate false triggers.
- **RAG Assistance**: Context-aware emergency procedures retrieved from a local knowledge base using **LangChain** and **ChromaDB**.
- **Premium Neural Voice (Edge-TTS)**: High-quality multilingual speech in **English**, **Hindi (Swara)**, and **Tamil (Pallavi)** using Microsoft Neural voices.
- **Visual Intelligence**: Real-time confidence gauges, severity-based UI themes, and "Confirmed Distress" visual alerts (frame flashing).
- **Browser Native**: High-performance WASM hand tracking inside a React/TypeScript dashboard.

---

## 🛠️ Architecture

```
Browser (React)                FastAPI Backend (localhost:8000)
──────────────────────         ─────────────────────────────────
Hand Landmarks (21 pts)  →WS→  Gesture Prediction (LSTM)
Facial Emotion (99 pts)  →WS→  Emotion Classification (MLP)
Webcam Feed (640x480)    →WS→  Signal Fusion & Severity Engine
Neural TTS Audio Play    ←WS←  RAG Advice (ChromaDB + LangChain)
```

---

## 🚀 Quick Start (Production Mode)

### 1. Install Dependencies
```bash
# Python Requirements
cd isl_v2
pip3 install -r requirements.txt
pip3 install langchain langchain-community langchain-huggingface chromadb sentence-transformers edge-tts tf-keras

# Frontend Requirements
cd frontend
npm install
```

### 2. Ingest Knowledge Base (RAG)
```bash
cd isl_v2
# Builds the vector database from backend/rag/docs/
python3 backend/rag/ingest.py
```

### 3. Train Emotion Model (Optional)
```bash
cd isl_v2
# Trains the facial classifier using synthetic action unit data
python3 train_emotion_model.py
```

### 4. Start the Application
**Terminal 1 (Backend):**
```bash
cd isl_v2 && python3 backend/app.py
```

**Terminal 2 (Frontend):**
```bash
cd isl_v2/frontend && npm run dev
```

**Access the dashboard:** [http://localhost:3000](http://localhost:3000)

---

## 🕹️ Native Desktop Fallback
If you prefer running without a browser, use the enhanced native prediction script with built-in telemetry:
```bash
cd isl_v2
python3 predict_v2.py
```

---

## 📂 Project Structure

- `backend/rag/`: Retrieval-Augmented Generation pipeline and docs.
- `emotion_engine.py`: Facial expression feature extraction (99-d vector).
- `fusion_engine.py`: Multi-modal signal fusion and severity rules.
- `speaker.py`: Non-blocking Edge-TTS implementation for premium voices.
- `frontend/`: React + TypeScript dashboard with DaisyUI.

---

## 🔴 Supported Gestures & Severity

| Gesture Label | Default Severity | High-Distress Severity |
|---|---|---|
| `call_ambulance` | 🔴 CRITICAL | 🔴 CRITICAL |
| `fire_emergency` | 🔴 CRITICAL | 🔴 CRITICAL |
| `women_help` | 🔴 CRITICAL | 🔴 CRITICAL |
| `call_police` | 🟠 HIGH | 🔴 CRITICAL |
| `i_am_in_pain` | 🟠 HIGH | 🔴 CRITICAL |
| `i_need_water` | 🟡 MEDIUM | 🟠 HIGH |
| `please_help_me` | 🟡 MEDIUM | 🟠 HIGH |
| `family_help` | 🟠 HIGH | 🔴 CRITICAL |

---

## 🧪 Verification Logs
The system includes built-in checkpoints for debugging. Check your terminal for:
- `[Python Checkpoint] Backend buffer hit 15 frames`
- `[Python Checkpoint] Gesture: [label] ([confidence])`
- `[Browser Checkpoint] WebSocket message received`
# ISL-Emergency-Sign-Language-Recognition-System-
