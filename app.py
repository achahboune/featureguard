from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any
import uuid
import datetime

app = FastAPI(title="FeatureGuard API", version="0.1.0")


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Simple health endpoint."""
    return {"status": "ok"}


class FlagTestResult(BaseModel):
    flag_name: str = Field(..., description="Name of the feature flag")
    variant: str = Field(..., description="Variant being tested (e.g., 'control' or 'treatment')")
    metric: str = Field(..., description="Metric evaluated for this variant")
    value: float = Field(..., description="Observed metric value")
    timestamp: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)


class FlagTestRequest(BaseModel):
    flag_name: str = Field(..., description="Feature flag to evaluate")
    variants: List[str] = Field(..., min_items=2, description="List of variants to compare")
    metric: str = Field(..., description="Metric to monitor (e.g., latency, error_rate)")
    thresholds: Dict[str, float] = Field(
        ..., description="Acceptable regression thresholds per variant"
    )

    @validator("thresholds")
    def check_thresholds(cls, v, values):
        variants = values.get("variants", [])
        missing = set(variants) - v.keys()
        if missing:
            raise ValueError(f"Thresholds missing for variants: {missing}")
        return v


# In‑memory store for demo purposes
_test_results: Dict[str, List[FlagTestResult]] = {}


@app.post("/run-test", response_model=Dict[str, Any])
async def run_flag_test(request: FlagTestRequest) -> Dict[str, Any]:
    """
    Simulate a continuous flag test.
    Returns a result per variant and indicates if any regression exceeds thresholds.
    """
    results = []
    regressions = []

    for variant in request.variants:
        # Simulated metric value (in a real system this would come from monitoring data)
        simulated_value = round(100 * (0.8 + 0.4 * uuid.uuid4().int % 100 / 100), 2)

        result = FlagTestResult(
            flag_name=request.flag_name,
            variant=variant,
            metric=request.metric,
            value=simulated_value,
        )
        results.append(result)

        # Check regression against provided threshold
        threshold = request.thresholds[variant]
        if simulated_value > threshold:
            regressions.append(
                {
                    "variant": variant,
                    "value": simulated_value,
                    "threshold": threshold,
                    "message": f"Regression detected for {variant}",
                }
            )

    # Store results for later retrieval (demo only)
    _test_results.setdefault(request.flag_name, []).extend(results)

    response = {
        "flag": request.flag_name,
        "metric": request.metric,
        "results": [r.dict() for r in results],
        "regressions": regressions,
        "timestamp": datetime.datetime.utcnow().isoformat(),
    }
    return response


@app.get("/history/{flag_name}", response_model=List[FlagTestResult])
async def get_flag_history(flag_name: str) -> List[FlagTestResult]:
    """
    Retrieve stored test results for a given flag.
    """
    if flag_name not in _test_results:
        raise HTTPException(status_code=404, detail="Flag not found")
    return _test_results[flag_name]
