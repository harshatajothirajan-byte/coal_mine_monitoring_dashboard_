# Mine Safety Dashboard

Open-source mine safety monitoring dashboard built with React, Vite, MQTT, and a FastAPI prediction API.

## What this repo includes

- A Vite + React frontend in the repo root
- A FastAPI backend in `backend/`
- Realtime MQTT telemetry support
- Prediction API integration for safety forecasting

## Open source

This project is licensed under the MIT License. See [LICENSE](./LICENSE).

## Local development

### Frontend

```bash
npm install
npm run dev
```

Create a `.env` file from `.env.example` if you need to override defaults.

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Environment variables

Frontend variables:

```env
VITE_MQTT_BROKER_URL=wss://broker.hivemq.com:8884/mqtt
VITE_MQTT_TOPIC=mine/safety
VITE_WOKWI_PROJECT_URL=https://wokwi.com/projects/457809281207767041
VITE_PREDICTION_API_URL=http://127.0.0.1:8000/api/v1/predictions
VITE_PREDICTION_SITE_ID=mine-site-01
VITE_PREDICTION_API_KEY=
```

## Deployment

Recommended hosting:

- Frontend: Vercel
- Backend: Render

### Deploy the backend on Render

1. Push this repo to GitHub.
2. In Render, create a new Web Service from the repo.
3. Set the Root Directory to `backend`.
4. Use the included `render.yaml` or configure:

```text
Build Command: pip install -r requirements.txt
Start Command: uvicorn app.main:app --host 0.0.0.0 --port 10000
```

5. After deployment, copy the backend URL.

### Deploy the frontend on Vercel

1. Import the GitHub repo into Vercel.
2. Framework preset: `Vite`
3. Build command: `npm run build`
4. Output directory: `dist`
5. Add the frontend environment variables in Vercel.
6. Set `VITE_PREDICTION_API_URL` to your deployed Render backend URL:

```env
VITE_PREDICTION_API_URL=https://your-render-service.onrender.com/api/v1/predictions
```

7. Deploy.

## Notes

- Deploying the app does not automatically publish the source code. This repo is open source because it now includes an MIT license and can be shared publicly.
- The MQTT broker URL can stay public for demos, but for production you may want a private broker and authentication.
- The backend currently allows all CORS origins. Tighten that for production if needed.
