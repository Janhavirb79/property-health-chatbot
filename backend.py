# backend.py
from fastapi import FastAPI, UploadFile, File
import pandas as pd
import io

app = FastAPI(title="Analytics Backend", description="API for Pricing, Forecast, Demand, etc.")


# ---------- Utility: Load Excel into DataFrame ----------
def load_excel(file: UploadFile) -> pd.DataFrame:
    contents = file.file.read()
    return pd.read_excel(io.BytesIO(contents))


# ---------- Pricing Analysis ----------
def analyze_pricing(df: pd.DataFrame) -> str:
    df["arrivaldate"] = pd.to_datetime(df["arrivaldate"])
    today = pd.Timestamp.today().normalize()

    case1_df = df[df["arrivaldate"].between(today, today + pd.Timedelta(days=90))]
    case1_pass = ((case1_df["X"] >= 0.9 * case1_df["Average"]) &
                  (case1_df["X"] <= 1.1 * case1_df["Average"])).sum()
    case1_result = "Pass" if case1_pass > 60 else "Fail"

    case2_df = df[df["arrivaldate"] > today + pd.Timedelta(days=90)]
    case2_pass = ((case2_df["X"] >= 0.9 * case2_df["Z"]) &
                  (case2_df["X"] <= 1.1 * case2_df["Z"])).sum()
    case2_result = "Pass" if case2_pass > 180 else "Fail"

    total_days = len(df)
    total_fail = (case1_result == "Fail") + (case2_result == "Fail")

    overall = "The pricing needs to be reviewed" if total_days > 0 and (total_fail / total_days) > 0.2 else "Pricing is good"

    return f"Case1 (Next 90 days): {case1_result}, Case2 (Beyond 90 days): {case2_result}, Overall: {overall}"


# ---------- Forecast Analysis (placeholder example) ----------
def analyze_forecast(df: pd.DataFrame) -> str:
    # You can later replace this with real forecast logic
    return "Forecast analysis not yet implemented."


# ---------- Demand Analysis (placeholder example) ----------
def analyze_demand(df: pd.DataFrame) -> str:
    # You can later replace this with real demand logic
    return "Demand analysis not yet implemented."


# ---------- API Endpoints ----------
@app.post("/analyze/pricing")
async def pricing_analysis(file: UploadFile = File(...)):
    df = load_excel(file)
    result = analyze_pricing(df)
    return {"result": result}


@app.post("/analyze/forecast")
async def forecast_analysis(file: UploadFile = File(...)):
    df = load_excel(file)
    result = analyze_forecast(df)
    return {"result": result}


@app.post("/analyze/demand")
async def demand_analysis(file: UploadFile = File(...)):
    df = load_excel(file)
    result = analyze_demand(df)
    return {"result": result}
