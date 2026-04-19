from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .model import predict
from .schemas import PredictionRequest, PredictionResponse


app = FastAPI(
    title="Mine Prediction API",
    version="0.1.0",
    description="Sample FastAPI service for site-specific mine safety predictions.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def healthcheck():
    return {"status": "ok"}


@app.post("/api/v1/predictions", response_model=PredictionResponse)
def create_prediction(request: PredictionRequest) -> PredictionResponse:
    return predict(request)
