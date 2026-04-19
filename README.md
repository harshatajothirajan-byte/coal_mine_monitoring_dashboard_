# Prediction API Scaffold

This backend is a starter FastAPI service for the frontend prediction integration already wired in the dashboard.

## What it does

- Exposes `POST /api/v1/predictions`
- Accepts the same payload shape the frontend sends from `src/utils/predictionService.js`
- Returns the same response shape the UI expects in `AIPredictionPanel`
- Uses a placeholder predictor so you can stand up the API before the trained model is ready

## Run locally

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Then set the frontend env:

```env
VITE_PREDICTION_API_URL=http://127.0.0.1:8000/api/v1/predictions
VITE_PREDICTION_SITE_ID=mine-site-01
VITE_PREDICTION_API_KEY=
```

## API contract

Request body:

```json
{
  "siteId": "mine-site-01",
  "futureSeconds": 600,
  "thresholds": {
    "gas": 400,
    "temperature": 50,
    "humidity": 85,
    "pressure": 1100,
    "vibration": 1.2
  },
  "currentReading": {
    "timestamp": "2026-04-18T09:00:00Z",
    "gas": 320,
    "temp": 38.4,
    "hum": 74,
    "pressure": 1008,
    "vibration": 0.42,
    "flame": 0,
    "alert": false,
    "fan": 0
  },
  "previousReading": {
    "timestamp": "2026-04-18T08:59:30Z",
    "gas": 315,
    "temp": 38.1,
    "hum": 73,
    "pressure": 1008,
    "vibration": 0.39,
    "flame": 0,
    "alert": false,
    "fan": 0
  },
  "history": []
}
```

Response highlights:

- `level`: `safe`, `warning`, or `critical`
- `message`: operator-facing alert text
- `safetyScore`: 0-100 composite score
- `gas`, `temperature`, `humidity`, `pressure`, `vibration`: per-metric forecast blocks
- `source`: should stay `"api"` in production responses

## Where to replace the placeholder model

Update `backend/app/model.py`:

- Swap `build_metric_prediction(...)` with calls to your trained model
- Load serialized artifacts from disk or a model registry
- Add site-specific features such as ventilation state, shaft ID, maintenance flags, and shift metadata
- Replace the placeholder diagnostics with real validation metrics from your held-out evaluation set

## Recommended production evolution

1. Add authentication and per-site access control.
2. Load a trained model artifact at startup.
3. Add structured logging for requests, latency, and model version.
4. Return `modelVersion` and `siteId` in the response.
5. Add offline validation and drift monitoring before automatic retraining.
