# ISL Emergency Sign Language Recognition System v2

Local Python + React system for recognizing 7 Indian Sign Language emergency gestures in real time and turning them into multilingual emergency alerts.

## Architecture

```text
┌──────────────────────┐
│ Webcam / Browser Cam │
└──────────┬───────────┘
           │
           ├─────────────── OpenCV + MediaPipe Hands ───────────────┐
           │                                                         │
           │                                                         v
           │                                             predict_v2.py fallback
           │                                             rolling 15-frame buffer
           │                                             local voice alert + logs
           │
           └──── Browser MediaPipe Hands ──> React Dashboard ──WS──> FastAPI
                                                        │             │
                                                        │             v
                                                        │      LSTM model (.keras)
                                                        │      top-3 predictions
                                                        │      multilingual messages
                                                        v
                                                Tailwind dashboard UI

Dataset CSV -> train_model_v2.py -> models/isl_lstm_model.keras + labels.json + confusion_matrix.png
```

## Setup

### Python

```bash
cd isl_v2
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Frontend

```bash
cd isl_v2/frontend
npm install
```

## Train The Model

The current dataset contains single-frame landmark rows. `train_model_v2.py` converts each frame into a pseudo-sequence of 15 frames, applies augmentation, trains the LSTM, prints a classification report, and saves the model assets.

```bash
cd isl_v2
python train_model_v2.py
```

Saved outputs:

- `models/isl_lstm_model.keras`
- `models/labels.json`
- `models/confusion_matrix.png`

## Collect More Data

Use the upgraded collector with an explicit label argument:

```bash
cd isl_v2
python collect_sentence_data_v2.py --label call_ambulance
```

Behavior:

- Saves one sample every second
- Shows a 3-2-1 countdown before save
- Displays current session count and total CSV count
- Flashes green when a sample is written

## Run The OpenCV Fallback

`predict_v2.py` works without the web frontend.

```bash
cd isl_v2
python predict_v2.py
```

Keyboard shortcuts:

- `e` switch voice/message language to English
- `h` switch voice/message language to Hindi
- `t` switch voice/message language to Tamil
- `q` quit

## Run The Backend

```bash
cd isl_v2
python backend/app.py
```

The backend loads the trained LSTM once at startup and serves HTTP + WebSocket inference on port `8000`.

## Run The Frontend

```bash
cd isl_v2/frontend
npm run dev
```

Open `http://localhost:3000`.

## API

### `POST /predict`

Request:

```json
{
  "landmarks": [126 floats]
}
```

Response:

```json
{
  "label": "call_ambulance",
  "confidence": 0.91,
  "top3": [
    { "label": "call_ambulance", "confidence": 0.91 },
    { "label": "please_help_me", "confidence": 0.06 },
    { "label": "women_help", "confidence": 0.03 }
  ]
}
```

Note: the `landmarks` array must contain 126 floats.

### `GET /labels`

Returns the trained label list:

```json
{
  "labels": ["call_ambulance", "call_police"]
}
```

### `GET /logs`

Returns the last 50 detection log lines from `logs/detections.log`.

### `WebSocket /ws`

Send:

```json
{
  "landmarks": [126 floats],
  "language": "en"
}
```

Receive:

```json
{
  "label": "call_ambulance",
  "confidence": 0.91,
  "top3": [
    { "label": "call_ambulance", "confidence": 0.91 },
    { "label": "please_help_me", "confidence": 0.06 },
    { "label": "women_help", "confidence": 0.03 }
  ],
  "message_en": "Calling ambulance please help",
  "message_hi": "कृपया एम्बुलेंस बुलाइए",
  "message_ta": "அம்புலன்ஸ் அழைக்கவும்",
  "helpline": "102"
}
```

## Project Layout

```text
isl_v2/
├── backend/
│   └── app.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── CameraFeed.jsx
│   │   │   ├── PredictionDisplay.jsx
│   │   │   ├── LanguageToggle.jsx
│   │   │   └── DetectionLog.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
├── models/
├── dataset_csv/
├── logs/
├── train_model_v2.py
├── predict_v2.py
├── collect_sentence_data_v2.py
├── speaker.py
├── requirements.txt
└── README.md
```
