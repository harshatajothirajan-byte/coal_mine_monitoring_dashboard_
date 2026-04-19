from __future__ import annotations

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field


PredictionLevel = Literal["safe", "warning", "critical"]
PredictionSource = Literal["api", "local"]


class Thresholds(BaseModel):
    gas: float = Field(default=400)
    temperature: float = Field(default=50)
    humidity: float = Field(default=85)
    pressure: float = Field(default=1100)
    vibration: float = Field(default=1.2)


class Reading(BaseModel):
    timestamp: float | int | str
    gas: float = Field(default=0)
    temp: float = Field(default=0)
    hum: float = Field(default=0)
    pressure: float = Field(default=0)
    vibration: float = Field(default=0)
    flame: float | int | bool = Field(default=0)
    alert: bool = Field(default=False)
    fan: float = Field(default=0)


class PredictionRequest(BaseModel):
    siteId: str = Field(min_length=1)
    futureSeconds: int = Field(default=600, ge=60, le=3600)
    thresholds: Thresholds
    currentReading: Optional[Reading] = None
    previousReading: Optional[Reading] = None
    history: List[Reading] = Field(default_factory=list)


class ConfidenceInterval(BaseModel):
    lower: float
    upper: float
    margin: float
    sampleCount: int = 0


class LeadTime(BaseModel):
    minutes: Optional[float] = None
    status: Literal["stable", "watch", "later", "breached"]
    confidence: float


class MetricDiagnostics(BaseModel):
    rmse: Optional[float] = None
    mae: Optional[float] = None
    latestActual: Optional[float] = None
    latestPredicted: Optional[float] = None
    latestAbsoluteError: Optional[float] = None
    sampleCount: int = 0
    residuals: List[float] = Field(default_factory=list)


class MetricPrediction(BaseModel):
    current: float
    previous: float
    futureSeconds: int
    rateOfChange: float
    acceleration: float
    predictedValue: float
    threshold: float
    trendFit: float
    exceedsThreshold: bool
    residuals: List[float] = Field(default_factory=list)
    historyPointsUsed: int = 0
    confidenceInterval: ConfidenceInterval
    diagnostics: MetricDiagnostics
    leadTime: LeadTime


class DiagnosticsEnvelope(BaseModel):
    sampleCount: int = 0
    perMetric: Dict[str, MetricDiagnostics] = Field(default_factory=dict)


class PredictionResponse(BaseModel):
    ready: bool
    futureSeconds: int
    deltaSeconds: float
    level: PredictionLevel
    message: str
    modelIdentity: str
    methodologyNote: str
    futureLabel: str
    gas: MetricPrediction
    temperature: MetricPrediction
    humidity: MetricPrediction
    pressure: MetricPrediction
    vibration: MetricPrediction
    exceededMetrics: List[str] = Field(default_factory=list)
    diagnostics: DiagnosticsEnvelope
    safetyScore: int
    source: PredictionSource = "api"
    serviceStatus: Literal["connected", "fallback", "local"] = "connected"
    serviceMessage: str = ""
