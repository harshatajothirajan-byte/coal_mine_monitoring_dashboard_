from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import sqrt
from typing import Dict, Iterable, List, Optional

from .schemas import (
    ConfidenceInterval,
    DiagnosticsEnvelope,
    LeadTime,
    MetricDiagnostics,
    MetricPrediction,
    PredictionRequest,
    PredictionResponse,
)


MODEL_IDENTITY = "Site prediction API placeholder"
MODEL_NOTE = (
    "This FastAPI service is a scaffold for a trained site-specific model. "
    "Replace the placeholder predictor with your calibrated XGBoost, LightGBM, or sequence model."
)
AI_METRICS = {
    "gas": {"label": "Gas", "threshold_field": "gas", "reading_field": "gas", "weight": 0.26},
    "temperature": {"label": "Temperature", "threshold_field": "temperature", "reading_field": "temp", "weight": 0.16},
    "humidity": {"label": "Humidity", "threshold_field": "humidity", "reading_field": "hum", "weight": 0.12},
    "pressure": {"label": "Pressure", "threshold_field": "pressure", "reading_field": "pressure", "weight": 0.18},
    "vibration": {"label": "Vibration", "threshold_field": "vibration", "reading_field": "vibration", "weight": 0.28},
}


@dataclass
class SeriesPoint:
    timestamp_ms: float
    value: float


def clamp(value: float, minimum: float, maximum: float) -> float:
    return min(max(value, minimum), maximum)


def format_forecast_window(seconds: int) -> str:
    if seconds % 60 == 0:
        minutes = seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    if seconds >= 60:
      return f"{seconds / 60:.1f} minutes"
    return f"{seconds} seconds"


def parse_timestamp(value: float | int | str | None) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        value = float(value)
        return value * 1000 if value < 10_000_000_000 else value
    if isinstance(value, str):
        try:
            return float(value) * 1000
        except ValueError:
            pass
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.timestamp() * 1000
        except ValueError:
            return None
    return None


def calculate_mean(values: Iterable[float]) -> float:
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def calculate_stddev(values: List[float]) -> float:
    if len(values) <= 1:
        return 0.0
    mean = calculate_mean(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    return sqrt(variance)


def rate_of_change(current: float, previous: float, delta_seconds: float) -> float:
    if delta_seconds <= 0:
        return 0.0
    return (current - previous) / delta_seconds


def build_series(history, reading_field: str, latest_timestamp_ms: float, lookback_seconds: int) -> List[SeriesPoint]:
    points: List[SeriesPoint] = []
    for reading in history:
        timestamp_ms = parse_timestamp(reading.timestamp)
        value = float(getattr(reading, reading_field, 0.0))
        if timestamp_ms is None:
            continue
        if timestamp_ms > latest_timestamp_ms or latest_timestamp_ms - timestamp_ms > lookback_seconds * 1000:
            continue
        points.append(SeriesPoint(timestamp_ms=timestamp_ms, value=value))
    return points


def build_metric_prediction(
    current: float,
    previous: float,
    threshold: float,
    future_seconds: int,
    delta_seconds: float,
    history,
    reading_field: str,
    latest_timestamp_ms: Optional[float],
) -> MetricPrediction:
    lookback_seconds = max(180, min(int(future_seconds * 1.5), 15 * 60))
    points = build_series(history, reading_field, latest_timestamp_ms or 0.0, lookback_seconds) if latest_timestamp_ms else []
    fallback_rate = rate_of_change(current, previous, delta_seconds)
    recent_values = [point.value for point in points[-5:]]
    smoothed_rate = fallback_rate
    if len(recent_values) >= 2 and delta_seconds > 0:
        smoothed_rate = rate_of_change(recent_values[-1], recent_values[0], max(delta_seconds * (len(recent_values) - 1), 1))
    blended_rate = fallback_rate * 0.45 + smoothed_rate * 0.55
    predicted_value = current + blended_rate * future_seconds
    residuals = [value - current for value in recent_values[:-1]]
    stddev = calculate_stddev(residuals)
    trend_noise = abs(blended_rate) * max(future_seconds / 60, 1) * 0.35
    horizon_noise = abs(current) * 0.015 * sqrt(max(future_seconds / 60, 1))
    margin = 1.96 * stddev + trend_noise + horizon_noise
    exceeds = predicted_value > threshold if threshold > 0 else False

    return MetricPrediction(
        current=current,
        previous=previous,
        futureSeconds=future_seconds,
        rateOfChange=blended_rate,
        acceleration=0.0,
        predictedValue=predicted_value,
        threshold=threshold,
        trendFit=0.62 if len(points) >= 4 else 0.35,
        exceedsThreshold=exceeds,
        residuals=residuals,
        historyPointsUsed=len(points),
        confidenceInterval=ConfidenceInterval(
            lower=predicted_value - margin,
            upper=predicted_value + margin,
            margin=margin,
            sampleCount=len(residuals),
        ),
        diagnostics=MetricDiagnostics(sampleCount=0, residuals=[]),
        leadTime=build_lead_time(current, threshold, blended_rate, future_seconds),
    )


def build_lead_time(current: float, threshold: float, slope: float, future_seconds: int) -> LeadTime:
    if threshold <= 0:
        return LeadTime(minutes=None, status="stable", confidence=0.42)
    if current >= threshold:
        return LeadTime(minutes=0, status="breached", confidence=0.99)
    if slope <= 0:
        return LeadTime(minutes=None, status="stable", confidence=0.42)
    seconds = (threshold - current) / slope
    return LeadTime(
        minutes=seconds / 60,
        status="watch" if seconds <= future_seconds else "later",
        confidence=clamp(0.58 + min(abs(slope) / max(threshold, 1), 0.08), 0.58, 0.92),
    )


def build_safety_score(metrics: Dict[str, MetricPrediction]) -> int:
    risk = 0.0
    for key, metric in metrics.items():
        weight = AI_METRICS[key]["weight"]
        threshold = max(metric.threshold, 1)
        ratio = max(metric.current / threshold, metric.predictedValue / threshold)
        normalized = clamp(ratio, 0, 1.4) / 1.4
        risk += weight * normalized
    return round(clamp((1 - risk) * 100, 0, 100))


def build_message(exceeded_labels: List[str], future_seconds: int) -> str:
    future_label = format_forecast_window(future_seconds)
    if not exceeded_labels:
        return f"Safe: All monitored parameters are forecast to remain within limits for the next {future_label}."
    if len(exceeded_labels) >= 2:
        return f"Critical: {', '.join(exceeded_labels)} are forecast to exceed safe limits within the next {future_label}."
    return f"Warning: {exceeded_labels[0]} is forecast to exceed its safe limit within the next {future_label}."


def predict(request: PredictionRequest) -> PredictionResponse:
    current = request.currentReading or (request.history[-1] if request.history else None)
    previous = request.previousReading or (request.history[-2] if len(request.history) >= 2 else current)

    if current is None or previous is None:
        zero_metric = build_metric_prediction(0, 0, 1, request.futureSeconds, 0, [], "gas", None)
        return PredictionResponse(
            ready=False,
            futureSeconds=request.futureSeconds,
            deltaSeconds=0,
            level="safe",
            message="Waiting for live MQTT data...",
            modelIdentity=MODEL_IDENTITY,
            methodologyNote=MODEL_NOTE,
            futureLabel=format_forecast_window(request.futureSeconds),
            gas=zero_metric,
            temperature=zero_metric.model_copy(update={"threshold": request.thresholds.temperature}),
            humidity=zero_metric.model_copy(update={"threshold": request.thresholds.humidity}),
            pressure=zero_metric.model_copy(update={"threshold": request.thresholds.pressure}),
            vibration=zero_metric.model_copy(update={"threshold": request.thresholds.vibration}),
            exceededMetrics=[],
            diagnostics=DiagnosticsEnvelope(sampleCount=0, perMetric={}),
            safetyScore=100,
        )

    current_ts = parse_timestamp(current.timestamp)
    previous_ts = parse_timestamp(previous.timestamp)
    delta_seconds = ((current_ts - previous_ts) / 1000) if current_ts and previous_ts and current_ts > previous_ts else 0.0

    metric_predictions: Dict[str, MetricPrediction] = {}
    for key, config in AI_METRICS.items():
        metric_predictions[key] = build_metric_prediction(
            current=float(getattr(current, config["reading_field"], 0.0)),
            previous=float(getattr(previous, config["reading_field"], 0.0)),
            threshold=float(getattr(request.thresholds, config["threshold_field"])),
            future_seconds=request.futureSeconds,
            delta_seconds=delta_seconds,
            history=request.history,
            reading_field=config["reading_field"],
            latest_timestamp_ms=current_ts,
        )

    exceeded = [AI_METRICS[key]["label"] for key, metric in metric_predictions.items() if metric.exceedsThreshold]
    level = "critical" if len(exceeded) >= 2 else "warning" if len(exceeded) == 1 else "safe"

    return PredictionResponse(
        ready=delta_seconds > 0,
        futureSeconds=request.futureSeconds,
        deltaSeconds=delta_seconds,
        level=level,
        message="Collecting enough live timing data to stabilize the forecast window..." if delta_seconds <= 0 else build_message(exceeded, request.futureSeconds),
        modelIdentity=MODEL_IDENTITY,
        methodologyNote=MODEL_NOTE,
        futureLabel=format_forecast_window(request.futureSeconds),
        gas=metric_predictions["gas"],
        temperature=metric_predictions["temperature"],
        humidity=metric_predictions["humidity"],
        pressure=metric_predictions["pressure"],
        vibration=metric_predictions["vibration"],
        exceededMetrics=exceeded,
        diagnostics=DiagnosticsEnvelope(sampleCount=0, perMetric={key: metric.diagnostics for key, metric in metric_predictions.items()}),
        safetyScore=build_safety_score(metric_predictions),
    )
