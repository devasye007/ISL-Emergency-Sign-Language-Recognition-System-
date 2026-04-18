# Project Technical Stack & Architecture
**ISL Emergency Recognition System v2.1**

## 1. Functional Features
| Feature | Implementation Library | Implementation Source |
|---|---|---|
| **ISL Gesture Recognition** | TensorFlow / LSTM | `backend/routes/websocket.py` (`_run_inference`) |
| **Facial Emotion Analysis** | MediaPipe FaceMesh / MLP | `emotion_engine.py` (`EmotionEngine`) |
| **Multimodal Signal Fusion** | Custom Rules-based Logic | `fusion_engine.py` (`fuse_signals`) |
| **RAG Emergency Advice** | LangChain / ChromaDB | `backend/rag/retriever.py` (`get_emergency_advice`) |
| **Neural Voice (Backend)** | edge-tts (Microsoft Neural) | `speaker.py` (`EdgeSpeaker`) |
| **Web Speech (Frontend)** | Web Speech API | `frontend/src/hooks/useSpeech.ts` |
| **Live Hand Tracking (WASM)** | MediaPipe Hands | `frontend/src/components/LiveFeed.tsx` |
| **Desktop Fallback Mode** | OpenCV / MediaPipe Tasks | `predict_v2.py` |
| **Automated Data Capture** | OpenCV / CSV | `collect_sentence_data_v2.py` |
| **Model Training Pipeline** | Keras / Scikit-learn | `train_model_v2.py`, `train_emotion_model.py` |

## 2. Core Technology Stack
| Technology | Version | Purpose in Project |
|---|---|---|
| **Python** | 3.9+ | Primary backend and ML training environment |
| **FastAPI** | >=0.104 | WebSocket server and API endpoints |
| **TensorFlow** | >=2.13 | LSTM and MLP model training/inference |
| **MediaPipe** | >=0.10 | Real-time hand and face landmark extraction |
| **React** | ^18.3.1 | Dashboard UI framework |
| **TypeScript** | ^6.0.3 | Frontend type safety and logic |
| **LangChain** | N/A (Latest) | RAG pipeline orchestration |
| **ChromaDB** | N/A (Latest) | Vector database for emergency advice |
| **Vite** | ^5.4.8 | Frontend build tool and dev server |
| **TailwindCSS** | ^3.4.13 | UI styling and layout |
| **DaisyUI** | ^5.5.19 | UI component library (Design System) |
| **edge-tts** | N/A (Latest) | Microsoft Edge Neural Voice synthesis |
| **OpenCV** | >=4.8 | Native window rendering and data collection |

## 3. Architecture Overview (Data Flow)
```text
[ USER CAMERA ]
       ↓
[ FRONTEND (LiveFeed.tsx) ] ──────────────────────────┐
       │ (1) Extract 21 Hand Landmarks (WASM)         │
       │ (2) Extract 99 Face Landmarks (JS Logic)     │ (3) Raw Frame (Desktop Fallback)
       ↓                                              │
[ WEBSOCKET (ws://localhost:8000/ws) ]                │         [ predict_v2.py ]
       ↓                                              │               │
[ BACKEND (FastAPI - websocket.py) ] <────────────────┘               │
       │                                                              │
       ├─► [ LSTM MODEL ] ────► Gesture Label (e.g. fire_emergency) ──┤
       │                                                              │
       ├─► [ MLP MODEL ] ─────► Emotion State (e.g. distress) ────────┤
       │                                                              │
       └─► [ FUSION ENGINE ] ─► Severity Estimate (CRITICAL/HIGH/MED) │
               │                                                      │
               ├─► [ CHROMADB ] ──► RAG Emergency Advice -------------┤
               │                                                      │
               └─► [ EDGE-TTS ] ──► Microsoft Swara/Aria Voice Audio ─┘
```

## 4. Annotated File Tree
```text
isl_v2/
├── backend/
│   ├── rag/
│   │   ├── docs/ ............. Source material for emergency advice (txt/pdf)
│   │   ├── ingest.py ......... Vector database creation script
│   │   └── retriever.py ...... ChromaDB search logic (Similarity Search)
│   ├── routes/
│   │   └── websocket.py ...... MAIN INFERENCE LOOP (WebSocket gateway)
│   ├── services/
│   │   ├── sentence_service .. Translation mapping for labels
│   │   └── severity_service .. Static severity categorization
│   └── app.py ................ FastAPI entry point
├── frontend/src/
│   ├── components/
│   │   ├── LiveFeed.tsx ...... Camera processor (MediaPipe WASM runner)
│   │   ├── EmotionPanel.tsx .. Fused signal visualization dashboard
│   │   ├── GestureCard.tsx ... Real-time prediction display
│   │   └── RAGAdvice.tsx ..... Emergency advice display
│   ├── hooks/
│   │   ├── useSocket.ts ...... WebSocket lifecycle management
│   │   └── useSpeech.ts ...... Browser Web Speech API fallback
│   └── App.tsx ............... Main dashboard composition
├── models/
│   ├── isl_lstm_model.keras .. Trained 15-frame gesture model
│   ├── emotion_model.keras ... Trained 99-feature facial model
│   └── labels.json ........... Ordered class labels for mapping
├── emotion_engine.py ......... Facial feature extraction (MediaPipe Tasks)
├── fusion_engine.py .......... Cross-modal signal logic (distress logic)
├── speaker.py ................ Azure Neural Voice wrapper (edge-tts)
├── predict_v2.py ............. Native OpenCV desktop client (fallback)
├── train_model_v2.py ......... ISL LSTM training pipeline
├── train_emotion_model.py .... Synthetic MLP training pipeline
├── requirements.txt .......... Python backend dependencies
├── package.json .............. Frontend React dependencies
└── README.md ................. User documentation and setup guide
```

## 5. Implementation Notes
- **Sequence Length**: Fixed at 15 frames for LSTM temporal context.
- **Fusion Weighting**: 65% Gesture Confidence / 35% Emotion Confidence.
- **Safety Fallback**: (Partial) System defaults to gesture-only if FaceMesh fails to detect a face.
- **Synthetic Training**: `emotion_model.keras` is currently trained on synthetic AU (Action Unit) data (todo: upgrade to AffectNet landmarks).
- **TTS Persistence**: `speaker.py` uses `afplay` (macOS) for playback to avoid conflicting with the Python process.
